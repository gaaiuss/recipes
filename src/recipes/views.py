import os
from typing import TYPE_CHECKING, Any

from django.db.models import Q
from django.db.models.aggregates import Count
from django.db.models.query import QuerySet
from django.forms.models import model_to_dict
from django.http import Http404, HttpRequest, JsonResponse
from django.shortcuts import render
from django.views.generic import DetailView, ListView
from dotenv import load_dotenv

from recipes.models import Recipe
from tag.models import Tag
from utils.pagination import make_pagination

if TYPE_CHECKING:
    from django.db.models.query import QuerySet
    from django.http.response import HttpResponse

load_dotenv()

PER_PAGE = int(os.environ.get("PER_PAGE", "6"))


def theory(request: HttpRequest) -> HttpResponse:
    template_name = "recipes/pages/theory.html"

    recipes = Recipe.objects.get_published()  # Our method from our manager

    number_of_recipes = recipes.aggregate(number=Count("id"))

    context = {"recipes": recipes, "number_of_recipes": number_of_recipes["number"]}

    return render(request=request, template_name=template_name, context=context)


class RecipeListViewBase(ListView):
    model = Recipe
    context_object_name = "recipes"
    ordering = ["-id"]

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        qs = qs.filter(is_published=True)
        # Used when you have a many to many relation
        # return qs.prefetch_related("author", "category")

        qs = qs.select_related("author", "category")
        return qs.prefetch_related("tags")

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        page_object, pagination_range = make_pagination(
            request=self.request,
            queryset=context.get("recipes"),  # type: ignore
            per_page=PER_PAGE,
        )
        context.update(
            {
                "recipes": page_object,
                "pagination_range": pagination_range,
            },
        )
        return context


class RecipeListViewHome(RecipeListViewBase):
    template_name = "recipes/pages/index.html"

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "title": "Home",
            },
        )
        return context


class RecipeListViewHomeApi(RecipeListViewBase):
    template_name = "recipes/pages/index.html"

    def render_to_response(
        self,
        context: dict[str, Any],
        **response_kwargs: Any,
    ) -> HttpResponse:
        recipes = self.get_context_data()["recipes"]
        recipes_list = recipes.object_list.values()

        return JsonResponse(list(recipes_list), safe=False)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "title": "Home API",
            },
        )
        return context


class RecipeListViewCategory(RecipeListViewBase):
    template_name = "recipes/pages/category.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()

        if not qs:
            raise Http404

        return qs.filter(
            category__id=self.kwargs.get("category_id"),
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "title": f"{context.get('recipes', [])[0].category.name} - Category",
            },
        )
        return context


class RecipeListViewSearch(RecipeListViewBase):
    template_name = "recipes/pages/search.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        search_term = self.request.GET.get("q", "").strip()

        if not search_term:
            raise Http404

        return qs.filter(
            Q(
                Q(title__icontains=search_term) | Q(description__icontains=search_term),
            ),
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        search_term = self.request.GET.get("q", "").strip()

        context.update(
            {
                "title": f"Search for '{search_term}'",
                "search_term": search_term,
                "additional_url_query": f"&q={search_term}",
            },
        )
        return context


class RecipeListViewTag(RecipeListViewBase):
    template_name = "recipes/pages/tag.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        return qs.filter(tags__slug=self.kwargs.get("slug", ""))

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        page_title = Tag.objects.filter(slug=self.kwargs.get("slug", "")).first()

        if not page_title:
            page_title = "No recipes found"

        page_title = f"{page_title} - Tag"

        context.update(
            {
                "title": page_title,
            },
        )
        return context


class RecipeDetail(DetailView):
    model = Recipe
    context_object_name = "recipe"
    template_name = "recipes/pages/recipe_detail.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        return qs.filter(is_published=True)

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)

        context.update(
            {
                "is_detail_page": True,
            },
        )
        return context


class RecipeDetailAPI(RecipeDetail):
    def render_to_response(
        self,
        context: dict[str, Any],
        **response_kwargs: Any,
    ) -> HttpResponse:
        recipe = self.get_context_data()["recipe"]
        recipe_dict = model_to_dict(recipe)

        recipe_dict["created_at"] = str(recipe.created_at)
        recipe_dict["updated_at"] = str(recipe.updated_at)

        if recipe_dict.get("cover"):
            recipe_dict["cover"] = (
                self.request.build_absolute_uri() + recipe_dict["cover"].url[1:]
            )
        else:
            recipe_dict["cover"] = ""

        del recipe_dict["is_published"]
        del recipe_dict["slug"]

        return JsonResponse(recipe_dict, safe=False)
