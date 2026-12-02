from typing import Any

from django import forms

from recipes.models import Recipe
from utils.django_forms import add_attr


class AuthorRecipeForm(forms.ModelForm):
    def __init__(self, *args: Any, **kwargs: Any) -> None:  # type: ignore  # noqa: ANN401
        super().__init__(*args, **kwargs)

        add_attr(
            field=self.fields.get("preparation_steps"),  # type: ignore
            attr_name="class",
            attr_val="span-2",
        )

        add_attr(
            field=self.fields.get("cover"),  # type: ignore
            attr_name="class",
            attr_val="span-2",
        )

    class Meta:
        model = Recipe

        fields = (
            "title",
            "description",
            "preparation_time",
            "preparation_time_unit",
            "servings",
            "servings_unit",
            "preparation_steps",
            "cover",
        )

        widgets = {
            "cover": forms.FileInput(
                attrs={
                    "class": "span-2",
                },
            ),
            "preparation_time_unit": forms.Select(
                choices={
                    ("Minutes", "Minutes"),
                    ("Hours", "Hours"),
                },
            ),
            "servings_unit": forms.Select(
                choices={
                    ("Portions", "Portions"),
                    ("Slices", "Slices"),
                },
            ),
        }
