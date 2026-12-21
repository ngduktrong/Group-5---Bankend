import json
from typing import Any


def parse_json_response(text: str) -> dict[str, Any]:
    return json.loads(text)

