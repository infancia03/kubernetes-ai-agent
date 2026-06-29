from typing import Any

from app.kubernetes.executor import KubectlExecutor
from app.kubernetes.parsing import get_nested, parse_json_output


def inspect_deployments(executor: KubectlExecutor) -> dict[str, Any]:
    result = executor.run(["get", "deployments", "-A", "-o", "json"])
    if not result.success:
        return {"healthy": False, "unhealthy_deployments": [], "error": result.stderr}

    payload, parse_error = parse_json_output(result.stdout)
    if parse_error:
        return {"healthy": False, "unhealthy_deployments": [], "error": parse_error}

    unhealthy_deployments = []
    for deployment in payload.get("items", []):
        finding = _inspect_deployment(deployment)
        if finding:
            unhealthy_deployments.append(finding)

    return {
        "healthy": len(unhealthy_deployments) == 0,
        "total_deployments": len(payload.get("items", [])),
        "unhealthy_deployments": unhealthy_deployments,
    }


def _inspect_deployment(deployment: dict[str, Any]) -> dict[str, Any] | None:
    desired = get_nested(deployment, ["spec", "replicas"], 0)
    available = get_nested(deployment, ["status", "availableReplicas"], 0)
    unavailable = get_nested(deployment, ["status", "unavailableReplicas"], 0)
    conditions = get_nested(deployment, ["status", "conditions"], [])

    unhealthy_conditions = [
        {
            "type": condition.get("type", ""),
            "status": condition.get("status", ""),
            "reason": condition.get("reason", ""),
            "message": condition.get("message", ""),
        }
        for condition in conditions
        if condition.get("type") in {"Available", "Progressing"}
        and condition.get("status") == "False"
    ]

    if unavailable or available < desired or unhealthy_conditions:
        return {
            "name": get_nested(deployment, ["metadata", "name"], ""),
            "namespace": get_nested(deployment, ["metadata", "namespace"], "default"),
            "desired_replicas": desired,
            "available_replicas": available,
            "unavailable_replicas": unavailable,
            "conditions": unhealthy_conditions,
        }

    return None
