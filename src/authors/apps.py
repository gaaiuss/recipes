from typing import Any

from django.apps import AppConfig


class AuthorsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "authors"

    # When this app is "ready"
    def ready(self, *args: Any, **kwargs: Any) -> None:
        # Connects the signals
        import authors.signals  # type: ignore  # noqa: F401, PLC0415

        return super().ready(*args, **kwargs)
