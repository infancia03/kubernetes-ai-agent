from typing import Any

from app.kubernetes.executor import KubectlExecutor
from app.kubernetes.parsing import get_nested, parse_json_output

EVENT_REASONS = {
    "FailedScheduling",
    "BackOff",
    "FailedMount",
    "FailedPull",
    "ErrImagePull",
    "Unhealthy",
}


def analyze_events(executor: KubectlExecutor) -> dict[str, Any]:
    result = executor.run(["get", "events", "-A", "-o", "json"])
    if not result.success:
        return {"healthy": False, "findings": [], "error": result.stderr}

    payload, parse_error = parse_json_output(result.stdout)
    if parse_error:
        return {"healthy": False, "findings": [], "error": parse_error}

    findings = []
    for event in payload.get("items", []):
        reason = event.get("reason", "")
        event_type = event.get("type", "")
        if reason in EVENT_REASONS or event_type == "Warning":
            findings.append(
                {
                    "namespace": get_nested(event, ["metadata", "namespace"], "default"),
                    "reason": reason,
                    "type": event_type,
                    "object": get_nested(event, ["involvedObject", "name"], ""),
                    "kind": get_nested(event, ["involvedObject", "kind"], ""),
                    "message": event.get("message", ""),
                }
            )

    return {
        "healthy": len(findings) == 0,
        "findings": findings[:50],
        "total_findings": len(findings),
    }
