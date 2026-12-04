import pytest
from django.contrib.auth.models import User
from django.urls import reverse
from selenium.webdriver.common.by import By

from .base import AuthorsBaseTest


@pytest.mark.functional_test
class AuthorsLoginTest(AuthorsBaseTest):
    def user_login_setup(self, username: str, password: str) -> None:
        """
        Submit form with given username and password.
        """
        # User opens the login page
        self.browser.get(self.live_server_url + reverse("authors:login"))

        # User sees the login form
        form = self.browser.find_element(By.CLASS_NAME, "main-form")
        username_field = self.get_web_element_by_placeholder(form, "Type your username")
        password_field = self.get_web_element_by_placeholder(form, "Type your password")

        # User send its user and pass
        username_field.send_keys(username)
        password_field.send_keys(password)

        # User submits the form
        form.submit()

    def test_user_valid_data_can_login_successfully(self) -> None:
        string_pass = "pass"
        user = User.objects.create_user(username="pauloguina", password=string_pass)

        # User send valid login credentials
        self.user_login_setup(username=user.username, password=string_pass)  # type: ignore

        # User sees the successful login message
        desired_msg = (
            f"You are logged in as {user.username}. See your recipes"
            " or click here to logout."
        )
        body_text = self.browser.find_element(By.TAG_NAME, "body").text

        if desired_msg not in body_text:
            msg = f"Message '{desired_msg}' not found in body text: {body_text}"
            raise AssertionError(msg)

    def test_login_create_raises_404_if_not_post_method(self) -> None:
        # User tries to access a non accessible page
        self.browser.get(self.live_server_url + reverse("authors:login_create"))

        desired_msg = "Not Found"
        body_text = self.browser.find_element(By.TAG_NAME, "body").text

        if desired_msg not in body_text:
            msg = f"Message '{desired_msg}' not found in body text: {body_text}"
            raise AssertionError(msg)

    def test_form_login_is_invalid(self) -> None:
        # User send empty login credentials
        self.user_login_setup(username=" ", password=" ")

        desired_msg = "Invalid username or password"
        body_text = self.browser.find_element(By.TAG_NAME, "body").text

        if desired_msg not in body_text:
            msg = f"Message '{desired_msg}' not found in body text: {body_text}"
            raise AssertionError(msg)

    def test_form_login_with_invalid_credentials(self) -> None:
        # User send its user and pass both invalid
        self.user_login_setup(username="invalid_user", password="invalid_pass")

        desired_msg = "Invalid credentials."
        body_text = self.browser.find_element(By.TAG_NAME, "body").text

        if desired_msg not in body_text:
            msg = f"Message '{desired_msg}' not found in body text: {body_text}"
            raise AssertionError(msg)
