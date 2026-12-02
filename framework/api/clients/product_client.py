from playwright.sync_api import APIRequestContext, APIResponse


class ProductApiClient:
    GET_PRODUCTS_PATH = "/api/productsList"

    def __init__(self, api_request_context: APIRequestContext) -> None:
        self.api_request_context = api_request_context

    def get_products(self, timeout: float | None = None) -> APIResponse:
        return self.api_request_context.get(
            url=self.GET_PRODUCTS_PATH,
            timeout=timeout
        )
