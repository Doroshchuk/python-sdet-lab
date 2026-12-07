from json import JSONDecodeError
from typing import Any

from playwright.sync_api import APIResponse


def parse_json_response(response: APIResponse) -> Any:
    try:
        return response.json()
    except JSONDecodeError as error:
        message = (
            "Failed to parse response as JSON. "
            f"HTTP status: {response.status}, "
            f"Content-Type: {response.headers.get('content-type')}, "
            f"Body length: {len(response.body())} bytes"
        )
        raise ValueError(message) from error
