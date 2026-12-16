import logging
import time

from playwright.sync_api import Page

from framework.config.settings import BASE_URL
from framework.pages.components.header import Header
from framework.utils.common import build_url

logger = logging.getLogger(__name__)


class BasePage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.header = Header(self.page)

    def open(self, path: str = "", *, timeout: float | None = None) -> None:
        url = build_url(BASE_URL, path)
        display_path = path or "/"
        logger.info("Opening page: %s", display_path)
        start_time = time.perf_counter()
        response = None
        navigation_completed = False
        try:
            response = self.page.goto(url, timeout=timeout)
            navigation_completed = True
        finally:
            duration_ms = (time.perf_counter() - start_time) * 1000
            if response is not None:
                logger.debug(
                    "Navigation to %s: HTTP %d, duration %.2f ms",
                    display_path,
                    response.status,
                    duration_ms,
                )
            elif navigation_completed:
                logger.debug(
                    "Navigation to %s returned no response after %.2f ms",
                    display_path,
                    duration_ms,
                )
            else:
                logger.debug(
                    "Navigation to %s failed after %.2f ms", display_path, duration_ms
                )

        assert response is not None, f"No navigation response received for {url}"
        assert response.ok, (
            f"Navigation failed: {url}. HTTP {response.status} {response.status_text}"
        )
