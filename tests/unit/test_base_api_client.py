import logging
from http import HTTPMethod
from typing import Any
from unittest.mock import Mock, patch

import pytest
from playwright.sync_api import APIRequestContext, APIResponse
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from framework.api.clients.base_api_client import BaseApiClient


@pytest.fixture
def mock_response() -> Mock:
    response = Mock(spec=APIResponse)
    response.status = 200
    return response


@pytest.fixture
def mock_request_context(mock_response: Mock) -> Mock:
    context = Mock(spec=APIRequestContext)
    context.fetch.return_value = mock_response
    return context


@pytest.fixture
def base_api_client(mock_request_context: Mock) -> BaseApiClient:
    return BaseApiClient(mock_request_context)


@pytest.mark.parametrize(
    "method, params, form, timeout",
    [
        pytest.param(
            HTTPMethod.GET,
            {"email": "test@example.com"},
            None,
            None,
            id="get-with-query-params",
        ),
        pytest.param(
            HTTPMethod.POST,
            None,
            {"email": "test@example.com", "password": "pass"},
            None,
            id="post-with-form-data",
        ),
        pytest.param(
            HTTPMethod.DELETE,
            None,
            {"email": "test@example.com", "password": "pass"},
            None,
            id="delete-with-form-data",
        ),
        pytest.param(
            HTTPMethod.GET,
            {"email": "test@example.com"},
            None,
            1000,
            id="get-with-custom-timeout",
        ),
    ],
)
def test_request_forwards_arguments(
    method: HTTPMethod,
    params: dict[str, Any] | None,
    form: dict[str, Any] | None,
    timeout: float | None,
    mock_request_context: Mock,
    base_api_client: BaseApiClient,
    mock_response: Mock,
) -> None:
    path = "/api/test"
    actual_response = base_api_client._request(
        method, path, params=params, form=form, timeout=timeout
    )

    mock_request_context.fetch.assert_called_once_with(
        method=method.value, url=path, params=params, form=form, timeout=timeout
    )

    assert actual_response is mock_response


def test_request_logs_response_metadata(
    base_api_client: BaseApiClient, caplog: pytest.LogCaptureFixture
) -> None:
    path = "/api/test"
    method = HTTPMethod.GET

    with caplog.at_level(logging.DEBUG, logger="framework.api.clients.base_api_client"):
        with patch(
            "framework.api.clients.base_api_client.time.perf_counter",
            side_effect=[10.0, 10.25],
        ):
            base_api_client._request(method, path)

    assert f"{method.value} {path}" in caplog.messages
    assert f"{method.value} {path} -> HTTP 200, duration 250.00 ms" in caplog.messages


def test_request_propagates_exception_and_logs_duration(
    mock_request_context: Mock,
    base_api_client: BaseApiClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    path = "/api/test"
    method = HTTPMethod.GET
    timeout_error = PlaywrightTimeoutError("Request timed out")
    mock_request_context.fetch.side_effect = timeout_error

    with caplog.at_level(logging.DEBUG, logger="framework.api.clients.base_api_client"):
        with patch(
            "framework.api.clients.base_api_client.time.perf_counter",
            side_effect=[10.0, 11.00],
        ):
            with pytest.raises(PlaywrightTimeoutError) as exc_info:
                base_api_client._request(method, path)

    assert exc_info.value is timeout_error
    assert f"{method.value} {path}" in caplog.messages
    assert f"{method.value} {path} request failed after 1000.00 ms" in caplog.messages
