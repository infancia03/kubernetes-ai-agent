from typing import Any

from app.kubernetes.executor import KubectlExecutor
from app.kubernetes.parsing import get_nested, parse_json_output


def inspect_network(executor: KubectlExecutor) -> dict[str, Any]:
    services_result = executor.run(["get", "svc", "-A", "-o", "json"])
    endpoints_result = executor.run(["get", "endpoints", "-A", "-o", "json"])

    errors = []
    if not services_result.success:
        errors.append(services_result.stderr)
    if not endpoints_result.success:
        errors.append(endpoints_result.stderr)
    if errors:
        return {"healthy": False, "findings": [], "error": " ".join(errors)}

    services_payload, services_error = parse_json_output(services_result.stdout)
    endpoints_payload, endpoints_error = parse_json_output(endpoints_result.stdout)
    if services_error or endpoints_error:
        return {
            "healthy": False,
            "findings": [],
            "error": services_error or endpoints_error,
        }

    endpoints_by_key = {
        _resource_key(endpoint): endpoint for endpoint in endpoints_payload.get("items", [])
    }
    findings = []

    for service in services_payload.get("items", []):
        service_type = get_nested(service, ["spec", "type"], "")
        if service_type == "ExternalName":
            continue

        key = _resource_key(service)
        endpoint = endpoints_by_key.get(key)
        subsets = endpoint.get("subsets", []) if endpoint else []
        selector = get_nested(service, ["spec", "selector"], {})

        if selector and not subsets:
            findings.append(
                {
                    "service": get_nested(service, ["metadata", "name"], ""),
                    "namespace": get_nested(service, ["metadata", "namespace"], "default"),
                    "issue": "Service has selectors but no ready endpoints",
                    "selector": selector,
                }
            )
        elif not selector and service_type != "ExternalName":
            findings.append(
                {
                    "service": get_nested(service, ["metadata", "name"], ""),
                    "namespace": get_nested(service, ["metadata", "namespace"], "default"),
                    "issue": "Service has no selector; verify this is intentional",
                    "selector": {},
                }
            )

    return {
        "healthy": len(findings) == 0,
        "total_services": len(services_payload.get("items", [])),
        "findings": findings,
    }


def _resource_key(resource: dict[str, Any]) -> str:
    namespace = get_nested(resource, ["metadata", "namespace"], "default")
    name = get_nested(resource, ["metadata", "name"], "")
    return f"{namespace}/{name}"
