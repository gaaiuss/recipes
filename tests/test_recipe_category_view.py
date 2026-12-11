from unittest.mock import patch

from django.urls import resolve, reverse

from recipes import views
from tests.test_recipe_base import RecipeTestBase


class RecipeCategoryViewTest(RecipeTestBase):
    def test_recipe_category_view_is_ok(self) -> None:
        view = resolve(reverse("recipes:category", kwargs={"category_id": 1000}))

        if view.func.view_class is not views.RecipeListViewCategory:
            msg = f"{view.func.view_class} is not {views.RecipeListViewCategory}"
            raise AssertionError(msg)

    def test_recipe_category_view_returns_404_if_no_recipes_found(self) -> None:
        response = self.client.get(
            reverse("recipes:category", kwargs={"category_id": 1000}),
        )
        code = 404

        if response.status_code != code:
            msg = f"Status code not 404, got {response.status_code}"
            raise AssertionError(msg)

    def test_recipe_category_template_loads_recipes(self) -> None:
        recipe = self.make_recipe(title="Category test")
        response = self.client.get(
            reverse("recipes:category", kwargs={"category_id": 1}),
        )
        content = response.content.decode("utf-8")

        if recipe.title not in content:
            msg = f"{recipe.title} not found in response content"
            raise AssertionError(msg)

    def test_recipe_category_template_do_not_loads_recipes_not_published(self) -> None:
        recipe = self.make_recipe(is_published=False)
        category_id = recipe.category.id  # type: ignore
        response = self.client.get(
            reverse("recipes:category", kwargs={"category_id": category_id}),
        )
        code = 404

        if response.status_code != code:
            msg = f"Status code not 404, got {response.status_code}"
            raise AssertionError(msg)

    def test_recipe_category_is_paginated(self) -> None:
        total_of_recipes = 9

        for i in range(total_of_recipes):
            author = self.make_author(username=f"u{i}")
            slug = f"s{i}"
            self.make_recipe(author=author, slug=slug)

        with patch("recipes.views.PER_PAGE", new=3):
            response = self.client.get(reverse("recipes:home"))
            recipes = response.context["recipes"]
            paginator = recipes.paginator

            number_of_elements_per_page = 3

            if paginator.num_pages != number_of_elements_per_page:
                msg = (
                    f"The number of pages '{paginator.num_pages}' is not "
                    f"equal to the intended value of '{number_of_elements_per_page}'."
                )
                raise AssertionError(msg)

            number_of_elements = len(paginator.get_page(1))

            if number_of_elements != number_of_elements_per_page:
                msg = (
                    f"The number of elements in page '{number_of_elements}' is not "
                    f"equal to the intended value of '{number_of_elements_per_page}'."
                )
                raise AssertionError(msg)

            number_of_elements = len(paginator.get_page(2))

            if number_of_elements != number_of_elements_per_page:
                msg = (
                    f"The number of elements in page '{number_of_elements}' is not "
                    f"equal to the intended value of '{number_of_elements_per_page}'."
                )
                raise AssertionError(msg)

            number_of_elements = len(paginator.get_page(3))

            if number_of_elements != number_of_elements_per_page:
                msg = (
                    f"The number of elements in page '{number_of_elements}' is not "
                    f"equal to the intended value of '{number_of_elements_per_page}'."
                )
                raise AssertionError(msg)
