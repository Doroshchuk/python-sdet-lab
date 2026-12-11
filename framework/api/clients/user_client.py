import logging
from dataclasses import asdict
from http import HTTPMethod

from playwright.sync_api import APIResponse

from framework.api.clients.base_api_client import BaseApiClient
from framework.api.models.user import UserPayload

logger = logging.getLogger(__name__)


class UserApiClient(BaseApiClient):
    CREATE_ACCOUNT_PATH = "/api/createAccount"
    GET_ACCOUNT_PATH = "/api/getUserDetailByEmail"
    DELETE_ACCOUNT_PATH = "/api/deleteAccount"

    def create_account(self, user_payload: UserPayload) -> APIResponse:
        logger.info("Creating user account for %s", user_payload.email)
        return self._request(
            HTTPMethod.POST, 
            self.CREATE_ACCOUNT_PATH, 
            form=asdict(user_payload)
        )

    def get_account(self, email: str) -> APIResponse:
        logger.info("Getting user account for %s", email)
        return self._request(
            HTTPMethod.GET, 
            self.GET_ACCOUNT_PATH, 
            params={"email": email}
        )

    def delete_account(self, email: str, password: str) -> APIResponse:
        logger.info("Deleting user account for %s", email)
        return self._request(
            HTTPMethod.DELETE, 
            self.DELETE_ACCOUNT_PATH, 
            form={"email": email, "password": password}
        )
