from typing import Any

from app.kubernetes.deployment_inspector import inspect_deployments
from app.kubernetes.events_analyzer import analyze_events
from app.kubernetes.executor import KubectlExecutor
from app.kubernetes.logs_collector import collect_logs
from app.kubernetes.network_inspector import inspect_network
from app.kubernetes.pod_inspector import inspect_pods


def start_investigation() -> dict[str, Any]:
    executor = KubectlExecutor()

    pods = inspect_pods(executor)
    problematic_pods = pods.get("problematic_pods", [])

    logs = collect_logs(executor, problematic_pods)
    events = analyze_events(executor)
    deployments = inspect_deployments(executor)
    network = inspect_network(executor)

    return {
        "pods": pods,
        "logs": logs,
        "events": events,
        "deployments": deployments,
        "network": network,
    }
