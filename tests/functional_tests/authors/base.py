import time
from typing import TYPE_CHECKING

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium.webdriver.common.by import By

from utils.browser import make_chrome_browser

if TYPE_CHECKING:
    from selenium.webdriver.remote.webelement import WebElement


class AuthorsBaseTest(StaticLiveServerTestCase):
    def setUp(self) -> None:
        self.browser = make_chrome_browser()
        return super().setUp()

    def tearDown(self) -> None:
        self.browser.quit()
        return super().tearDown()

    def sleep(self, seconds: int = 5) -> None:
        time.sleep(seconds)

    def get_web_element_by_placeholder(
        self,
        web_element: WebElement,
        placeholder: str,
    ) -> WebElement:
        return web_element.find_element(
            By.XPATH,
            f"//input[@placeholder='{placeholder}']",
        )
