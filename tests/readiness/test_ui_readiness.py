
import pytest
from playwright.sync_api import Page, expect

from framework.pages.home_page import HomePage


@pytest.mark.usefixtures("block_ad_request")
def test_ui_readiness(page: Page) -> None:
    home_page = HomePage(page)
    home_page.open(timeout=15_000)
    expect(home_page.header.signup_login_link).to_be_visible(
        timeout=5_000
    )
    pytest.fail("Simulated readiness failure")