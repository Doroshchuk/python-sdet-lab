import pytest
from framework.api.clients.product_client import ProductApiClient
from framework.api.models.responses import ProductsReadinessResponse
from framework.utils.api import parse_json_response


def test_api_readiness(product_api_client: ProductApiClient) -> None:
    get_response = product_api_client.get_products(timeout=10_000)
    assert get_response.status == 200, (
        f"API readiness check failed. "
        f"HTTP status: {get_response.status}"
    )
    get_result = ProductsReadinessResponse.model_validate(
        parse_json_response(get_response)
    )
    assert get_result.response_code == 200, (
        f"Unexpected application response code: "
        f"{get_result.response_code}"
    )
    pytest.fail("Simulated readiness failure")