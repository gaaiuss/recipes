from typing import TYPE_CHECKING

from .environment import BASE_DIR

if TYPE_CHECKING:
    from pathlib import Path

TEMPLATES: list[dict[str, str | bool | dict[str, list[str]] | list[Path]]] = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            BASE_DIR / "base_templates",
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]
