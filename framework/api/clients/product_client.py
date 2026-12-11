import logging
from http import HTTPMethod

from playwright.sync_api import APIResponse

from framework.api.clients.base_api_client import BaseApiClient

logger = logging.getLogger(__name__)


class ProductApiClient(BaseApiClient):
    GET_PRODUCTS_PATH = "/api/productsList"

    def get_products(self, timeout: float | None = None) -> APIResponse:
        logger.info("Getting products")
        return self._request(
            HTTPMethod.GET, 
            self.GET_PRODUCTS_PATH, 
            timeout=timeout
        )
