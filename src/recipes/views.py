import os
from typing import TYPE_CHECKING, Any

from django.db.models import Q
from django.db.models.query import QuerySet
from django.http import Http404
from django.shortcuts import get_list_or_404, get_object_or_404, render
from django.views.generic import ListView
from dotenv import load_dotenv

from recipes.models import Recipe
from utils.pagination import make_pagination

if TYPE_CHECKING:
    from django.db.models.query import QuerySet
    from django.http import HttpRequest, HttpResponse

load_dotenv()

PER_PAGE = int(os.environ.get("PER_PAGE", "6"))


class RecipeListViewBase(ListView):
    model = Recipe
    context_object_name = "recipes"
    ordering = ["-id"]

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        return qs.filter(is_published=True)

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


class RecipeListViewCategory(RecipeListViewBase):
    template_name = "recipes/pages/category.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        return qs.filter(
            category__id=self.kwargs.get("category_id"),
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "title": "Category",
            },
        )
        return context


class RecipeListViewSearch(RecipeListViewBase):
    template_name = "recipes/pages/category.html"

    def get_queryset(self) -> QuerySet[Any, Any]:
        qs = super().get_queryset()
        search_term = self.request.GET.get("q", "").strip()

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


def category(request: HttpRequest, category_id: int) -> HttpResponse:
    recipes = get_list_or_404(Recipe, category__id=category_id, is_published=True)

    category_name = f"{recipes[0].category.name}"  # type: ignore

    page_object, pagination_range = make_pagination(
        request=request,
        queryset=recipes,
        per_page=PER_PAGE,
    )

    context = {
        "recipes": page_object,
        "pagination_range": pagination_range,
        "title": category_name,
    }

    return render(request, "recipes/pages/category.html", context)


def recipe_detail(request: HttpRequest, recipe_id: int) -> HttpResponse:
    recipe = get_object_or_404(Recipe, pk=recipe_id, is_published=True)
    context = {
        "recipe": recipe,
        "is_detail_page": True,
    }
    return render(request, "recipes/pages/recipe_detail.html", context)


def search(request: HttpRequest) -> HttpResponse:
    template_name = "recipes/pages/search.html"
    search_term = request.GET.get("q", "").strip()

    if not search_term:
        msg = f"Term {search_term} not found in template {template_name} url"
        raise Http404(msg)

    recipes = Recipe.objects.filter(
        Q(
            Q(title__icontains=search_term) | Q(description__icontains=search_term),
        ),
        is_published=True,
    ).order_by("-id")

    page_object, pagination_range = make_pagination(
        request=request,
        queryset=recipes,
        per_page=PER_PAGE,
    )

    context = {
        "title": f"Search for {search_term}",
        "search_term": search_term,
        "recipes": page_object,
        "pagination_range": pagination_range,
        "additional_url_query": f"&q={search_term}",
    }

    return render(request=request, template_name=template_name, context=context)
