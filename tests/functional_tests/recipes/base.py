import os
import time

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from dotenv import load_dotenv

from tests.test_recipe_base import RecipeMixin
from utils.browser import make_chrome_browser, make_firefox_browser

load_dotenv()

WEB_DRIVER_NAME = os.getenv("WEB_DRIVER_NAME", "")


class RecipeBaseFunctionalTest(StaticLiveServerTestCase, RecipeMixin):
    def setUp(self) -> None:
        if WEB_DRIVER_NAME == "chrome":
            self.browser = make_chrome_browser()
        else:
            self.browser = make_firefox_browser()

        return super().setUp()

    def tearDown(self) -> None:
        self.browser.quit()
        return super().tearDown()

    def sleep(self, seconds: int = 5) -> None:
        time.sleep(seconds)
