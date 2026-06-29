from typing import Any

from app.kubernetes.executor import KubectlExecutor

FAILURE_KEYWORDS = [
    "exception",
    "error",
    "failed",
    "failure",
    "connection refused",
    "connection timed out",
    "missing",
    "not found",
    "env",
    "startup",
    "crash",
]


def collect_logs(
    executor: KubectlExecutor,
    problematic_pods: list[dict[str, str]],
    tail_lines: int = 120,
    max_relevant_lines: int = 25,
) -> dict[str, Any]:
    logs = []

    for pod in problematic_pods:
        name = pod["name"]
        namespace = pod.get("namespace", "default")
        result = executor.run(
            [
                "logs",
                name,
                "-n",
                namespace,
                "--all-containers=true",
                f"--tail={tail_lines}",
            ]
        )

        relevant_lines = _extract_relevant_lines(result.stdout, max_relevant_lines)
        logs.append(
            {
                "pod": name,
                "namespace": namespace,
                "success": result.success,
                "summary": relevant_lines,
                "error": result.stderr if not result.success else "",
            }
        )

    return {
        "checked_pods": len(problematic_pods),
        "items": logs,
    }


def _extract_relevant_lines(log_output: str, max_lines: int) -> list[str]:
    lines = [line.strip() for line in log_output.splitlines() if line.strip()]
    matching_lines = [
        line
        for line in lines
        if any(keyword in line.lower() for keyword in FAILURE_KEYWORDS)
    ]

    selected = matching_lines or lines[-max_lines:]
    return selected[:max_lines]
