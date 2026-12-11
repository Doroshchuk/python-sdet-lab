import logging
import time
from http import HTTPMethod
from typing import Any

from playwright.sync_api import APIRequestContext, APIResponse

logger = logging.getLogger(__name__)


class BaseApiClient:
    def __init__(self, api_request_context: APIRequestContext) -> None:
        self.api_request_context = api_request_context

    def _request(self, 
        method: HTTPMethod, 
        path: str, 
        *,
        params: dict[str, Any] | None = None, 
        form: dict[str, Any] | None = None,
        timeout: float | None = None
    ) -> APIResponse:
        logger.debug("%s %s", method.value, path)
        response: APIResponse | None = None
        start_time = time.perf_counter()
        try:
            response = self.api_request_context.fetch(
                method=method.value,
                url=path,
                params=params,
                form=form,
                timeout=timeout
            )
            return response
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            if response is not None:
                logger.debug(
                    "%s %s -> HTTP %d, duration %.2f ms", 
                    method.value, 
                    path, 
                    response.status, 
                    duration_ms
                )
            else:
                logger.debug(
                    "%s %s request failed after %.2f ms", 
                    method.value, 
                    path, 
                    duration_ms
                )