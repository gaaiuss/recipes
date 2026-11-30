from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthorRegisterFormUnitTest(TestCase):
    def test_user_tries_to_logout_using_get_method(self) -> None:
        string_pass = "guina_pass"
        User.objects.create_user(username="pauloguina", password=string_pass)

        self.client.login(username="pauloguina", password=string_pass)

        response = self.client.get(reverse("authors:logout"), follow=True)
        content = response.content.decode("utf-8")
        error_message = "Invalid logout method"

        if error_message not in content:
            msg = f"Error message '{error_message}' not found in content: {content}"
            raise AssertionError(msg)

    def test_user_tries_to_logout_using_another_user(self) -> None:
        string_pass = "guina_pass"
        User.objects.create_user(username="pauloguina", password=string_pass)
        self.client.login(username="pauloguina", password=string_pass)

        response = self.client.post(
            reverse("authors:logout"),
            follow=True,
            data={"username": "another_user"},
        )

        content = response.content.decode("utf-8")
        error_message = "User trying to logout is not the current user logged in"

        if error_message not in content:
            msg = f"Error message '{error_message}' not found in content: {content}"
            raise AssertionError(msg)

    def test_user_logout_successfully(self) -> None:
        string_pass = "guina_pass"
        User.objects.create_user(username="pauloguina", password=string_pass)
        self.client.login(username="pauloguina", password=string_pass)

        response = self.client.post(
            reverse("authors:logout"),
            data={"username": "pauloguina"},
            follow=True,
        )

        content = response.content.decode("utf-8")
        success_message = "Successfully logged out"

        if success_message not in content:
            msg = f"Error message '{success_message}' not found in content: {content}"
            raise AssertionError(msg)
