from collections.abc import Callable

import pytest
from playwright.sync_api import expect

from framework.api.clients.user_client import UserApiClient
from framework.api.models.responses import BaseResponse
from framework.models.user_registration_data import UserRegistrationData
from framework.pages.home_page import HomePage
from framework.pages.signup_and_login_page import SignupAndLoginPage
from framework.utils.api import parse_json_response


# Test Case 1
@pytest.mark.smoke
def test_register_successfully(
    home_page: HomePage,
    signup_login_page: SignupAndLoginPage,
    user_registration_data: UserRegistrationData,
    register_user_cleanup: Callable[[str, str], None],
) -> None:
    register_user_cleanup(user_registration_data.email, user_registration_data.password)
    signup_page = signup_login_page.signup(
        name=user_registration_data.name, email=user_registration_data.email
    )

    expect(signup_page.account_info_title).to_be_visible()

    account_created_page = signup_page.create_account(user_registration_data)

    expect(account_created_page.title).to_be_visible()

    account_created_page.continue_to_home_page()

    expect(home_page.header.logged_in_as_link).to_be_visible()
    expect(home_page.header.logged_in_as_link).to_have_text(
        f"Logged in as {user_registration_data.name}"
    )


def test_delete_account_successfully(
    registered_user: UserRegistrationData,
    home_page: HomePage,
    user_api_client: UserApiClient,
) -> None:
    signup_login_page = home_page.header.go_to_signup_login_page()
    signup_login_page.login(registered_user.email, registered_user.password)

    expect(home_page.header.logged_in_as_link).to_have_text(
        f"Logged in as {registered_user.name}"
    )

    account_deleted_page = home_page.header.delete_account()
    expect(account_deleted_page.title).to_be_visible()
    account_deleted_page.continue_to_home_page()
    expect(home_page.header.signup_login_link).to_be_visible()

    get_response = user_api_client.get_account(registered_user.email)
    assert get_response.ok, get_response.text()
    get_result = BaseResponse.model_validate(parse_json_response(get_response))
    assert get_result.response_code == 404, (
        f"Account shouldn`t longer exist {get_result.text()}"
    )
