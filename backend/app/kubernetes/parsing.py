import json
from typing import Any


def parse_json_output(stdout: str) -> tuple[dict[str, Any], str | None]:
    try:
        return json.loads(stdout), None
    except json.JSONDecodeError as error:
        return {}, f"Unable to parse kubectl JSON output: {error}"


def get_nested(data: dict[str, Any], path: list[str], default: Any = None) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
    return default if current is None else current
