import logging
import re
from collections.abc import Callable
from pathlib import Path

import allure
import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from framework.api.clients.product_client import ProductApiClient
from framework.api.clients.user_client import UserApiClient
from framework.api.mappers.user_mapper import map_user_registration_data_to_payload
from framework.api.models.responses import BaseResponse, MessageResponse
from framework.config.settings import BASE_URL
from framework.factories.user_registration_data_factory import (
    UserRegistrationDataFactory,
)
from framework.models.user_registration_data import UserRegistrationData
from framework.utils.api import parse_json_response

logger = logging.getLogger(__name__)


@pytest.fixture
def api_request_context(playwright: Playwright) -> APIRequestContext:
    logger.debug("Creating API request context")
    context = playwright.request.new_context(base_url=BASE_URL)
    yield context
    logger.debug("Disposing API request context")
    context.dispose()


@pytest.fixture
def user_api_client(api_request_context: APIRequestContext) -> UserApiClient:
    return UserApiClient(api_request_context)


@pytest.fixture
def product_api_client(api_request_context: APIRequestContext) -> ProductApiClient:
    return ProductApiClient(api_request_context)


@pytest.fixture
def user_registration_data() -> UserRegistrationData:
    return UserRegistrationDataFactory.create()


@pytest.fixture
def registered_user(
    user_api_client: UserApiClient,
    user_registration_data: UserRegistrationData,
    register_user_cleanup: Callable[[str, str], None],
) -> UserRegistrationData:
    logger.info("Preparing test account")
    user_payload = map_user_registration_data_to_payload(user_registration_data)
    register_user_cleanup(user_payload.email, user_payload.password)
    create_response = user_api_client.create_account(user_payload)
    assert create_response.ok, create_response.text()
    create_result = MessageResponse.model_validate(parse_json_response(create_response))
    assert create_result.response_code == 201
    return user_registration_data


@pytest.fixture
def register_user_cleanup(
    request: pytest.FixtureRequest, user_api_client: UserApiClient
) -> Callable[[str, str], None]:
    def register(email: str, password: str) -> None:
        def cleanup() -> None:
            logger.info("User cleanup started")
            get_response = user_api_client.get_account(email)
            assert get_response.ok, get_response.text()
            get_result = BaseResponse.model_validate(parse_json_response(get_response))
            if get_result.response_code == 404:
                logger.debug("Account already absent; skipping deletion")
                return

            assert get_result.response_code == 200, (
                f"Unexpected response during account lookup: {get_response.text()}"
            )
            delete_response = user_api_client.delete_account(email, password)
            assert delete_response.ok, delete_response.text()
            delete_result = BaseResponse.model_validate(
                parse_json_response(delete_response)
            )
            assert delete_result.response_code == 200, (
                f"Account cleanup failed for {email}: {delete_response.text()}"
            )
            logger.info("User cleanup completed")

        request.addfinalizer(cleanup)
        logger.debug("Registered test account cleanup")

    return register


@pytest.fixture
def block_ad_request(page: Page) -> None:
    """Block third-party ad requests that may cause flaky UI tests."""
    logger.debug("Blocking third-party ad requests")
    page.route("**/*doubleclick.net/**", lambda route: route.abort())


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call) -> None:
    outcome = yield
    report: pytest.TestReport = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)


# A regular expression to match the file names of the screenshots taken on test failures
SCREENSHOT_NAME_PATTERN = re.compile(r"^test-failed-\d+\.png$")


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item, nextitem):
    yield

    report: pytest.TestReport | None = getattr(item, "rep_call", None)

    if report is None or not report.failed:
        return

    artifacts_dir = item.funcargs.get("output_path")
    if not artifacts_dir:
        return

    artifacts_dir_path = Path(artifacts_dir)
    for file in artifacts_dir_path.iterdir():
        if file.is_file() and SCREENSHOT_NAME_PATTERN.match(file.name):
            logger.debug("Attaching failure screenshot: %s", file.name)
            allure.attach.file(
                str(file),
                name="Failure screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
