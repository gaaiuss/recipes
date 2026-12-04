from typing import Any

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.views import View

from authors.forms.recipe_form import AuthorRecipeForm
from recipes.models import Recipe


@method_decorator(
    # This is a restricted view as you need to be logged in to logout.
    login_required(
        login_url="authors:login",
        # This is the location that you will be redirected after you login.
        # The next word redirects the user to the location that he tried to access
        # before, when it was not logged in.
        redirect_field_name="next",
    ),
    name="dispatch",
)
class DashboardRecipe(View):
    def get_recipe(self, recipe_id: int | None = None) -> Recipe | None:
        recipe = None

        if recipe_id is not None:
            recipe = Recipe.objects.filter(
                is_published=False,
                author=self.request.user,
                pk=recipe_id,
            ).first()

            if not recipe:
                raise Http404

        return recipe

    def render_recipe(
        self,
        template_name: str,
        context: dict[str, Any],
    ) -> HttpResponse:
        return render(
            request=self.request,
            template_name=template_name,
            context=context,
        )

    def get(self, request: HttpResponse, recipe_id: int | None = None) -> HttpResponse:  # noqa: ARG002
        template_name = "authors/pages/dashboard_recipe.html"
        title = "Edit Recipe"
        recipe = self.get_recipe(recipe_id)
        form = AuthorRecipeForm(instance=recipe)

        context = {
            "form": form,
            "title": title,
        }

        return self.render_recipe(template_name=template_name, context=context)

    def post(self, request: HttpRequest, recipe_id: int | None = None) -> HttpResponse:
        template_name = "authors/pages/dashboard_recipe.html"
        title = "Edit Recipe"

        recipe = self.get_recipe(recipe_id)

        form = AuthorRecipeForm(
            data=request.POST or None,
            files=request.FILES or None,
            instance=recipe,
        )

        if form.is_valid():
            # Here we guarantee that the form is valid and we can try to save it.
            # We say try because there are some required fields that need to be
            # filled before saving, so we will do it in the following way
            recipe = form.save(commit=False)

            recipe.author = request.user
            recipe.preparation_steps_is_html = False
            recipe.is_published = False

            recipe.save()  # Now we can safelly save the data on our database.

            msg = "Recipe saved successfully!"
            messages.success(request=request, message=msg)

            return redirect(reverse("authors:dashboard_recipe_edit", args=(recipe.id,)))

        context = {
            "form": form,
            "title": title,
        }

        return self.render_recipe(template_name=template_name, context=context)


@method_decorator(
    # This is a restricted view as you need to be logged in to logout.
    login_required(
        login_url="authors:login",
        # This is the location that you will be redirected after you login.
        # The next word redirects the user to the location that he tried to access
        # before, when it was not logged in.
        redirect_field_name="next",
    ),
    name="dispatch",
)
class DashboardRecipeDelete(DashboardRecipe):
    def post(self, *args: Any, **kwargs: Any) -> HttpResponse:  # noqa: ANN401, ARG002
        recipe = self.get_recipe(self.request.POST.get("id"))  # type: ignore

        if recipe is not None:
            recipe.delete()

        messages.success(request=self.request, message="Recipe deleted successfully!")

        return redirect(reverse("authors:dashboard"))
