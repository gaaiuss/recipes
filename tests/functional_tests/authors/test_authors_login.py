import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from selenium.webdriver.common.by import By

from .base import AuthorsBaseTest


@pytest.mark.functional_test
class AuthorsLoginTest(AuthorsBaseTest):
    def test_user_valid_data_can_login_successfully(self):
        string_pass = "pass"  # noqa: S105
        user = User.objects.create_user(username="pauloguina", password=string_pass)

        # User opens the login page
        self.browser.get(self.live_server_url + reverse("authors:login"))

        # User sees the login form
        form = self.browser.find_element(By.CLASS_NAME, "main-form")
        username_field = self.get_web_element_by_placeholder(form, "Type your username")
        password_field = self.get_web_element_by_placeholder(form, "Type your password")

        # User send its user and pass
        username_field.send_keys(user.username)
        password_field.send_keys(string_pass)

        # User submits the form
        form.submit()

        # User sees the successful login message
        desired_msg = f"You are logged in as {user.username}. Logout"
        body_text = self.browser.find_element(By.TAG_NAME, "body").text

        if desired_msg not in body_text:
            msg = f"Message '{desired_msg}' not found in body text: {body_text}"
            raise AssertionError(msg)

        # End test
        self.sleep()
