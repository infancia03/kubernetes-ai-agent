from typing import Any

from app.kubernetes.executor import KubectlExecutor
from app.kubernetes.parsing import get_nested, parse_json_output

UNHEALTHY_REASONS = {
    "CrashLoopBackOff",
    "ImagePullBackOff",
    "ErrImagePull",
    "Pending",
    "Error",
    "OOMKilled",
    "ContainerCreating",
}


def inspect_pods(executor: KubectlExecutor) -> dict[str, Any]:
    result = executor.run(["get", "pods", "-A", "-o", "json"])
    if not result.success:
        return {
            "healthy": False,
            "problematic_pods": [],
            "error": result.stderr,
            "command": result.to_dict(),
        }

    payload, parse_error = parse_json_output(result.stdout)
    if parse_error:
        return {"healthy": False, "problematic_pods": [], "error": parse_error}

    problematic_pods = []
    for pod in payload.get("items", []):
        problem = _detect_pod_problem(pod)
        if problem:
            problematic_pods.append(problem)

    return {
        "healthy": len(problematic_pods) == 0,
        "total_pods": len(payload.get("items", [])),
        "problematic_pods": problematic_pods,
    }


def _detect_pod_problem(pod: dict[str, Any]) -> dict[str, str] | None:
    name = get_nested(pod, ["metadata", "name"], "")
    namespace = get_nested(pod, ["metadata", "namespace"], "default")
    phase = get_nested(pod, ["status", "phase"], "")

    if phase in UNHEALTHY_REASONS:
        return {"name": name, "namespace": namespace, "status": phase}

    for container_status in get_nested(pod, ["status", "containerStatuses"], []):
        state = container_status.get("state", {})
        last_state = container_status.get("lastState", {})

        waiting_reason = get_nested(state, ["waiting", "reason"])
        terminated_reason = get_nested(state, ["terminated", "reason"])
        last_terminated_reason = get_nested(last_state, ["terminated", "reason"])

        for reason in [waiting_reason, terminated_reason, last_terminated_reason]:
            if reason in UNHEALTHY_REASONS:
                return {
                    "name": name,
                    "namespace": namespace,
                    "container": container_status.get("name", ""),
                    "status": reason,
                }

    return None
