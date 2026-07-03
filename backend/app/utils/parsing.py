import json
import re
from typing import Any


def safe_json_loads(payload: str, fallback: Any):
    try:
        return json.loads(payload)
    except json.JSONDecodeError:
        pass

    # Attempt to salvage JSON from markdown fenced output.
    match = re.search(r"```json\s*(.*?)\s*```", payload, flags=re.DOTALL | re.IGNORECASE)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            return fallback
    return fallback
