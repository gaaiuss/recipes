from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from recipes import views

app_name = "recipes"

# More specific above, more variable bellow.
urlpatterns = [
    path("", views.RecipeListViewHome.as_view(), name="home"),
    path("recipes/search/", views.RecipeListViewSearch.as_view(), name="search"),
    path("recipes/tags/<slug:slug>/", views.RecipeListViewTag.as_view(), name="tag"),
    path(
        "recipes/category/<int:category_id>/",
        views.RecipeListViewCategory.as_view(),
        name="category",
    ),
    path(
        "recipes/recipe/<int:pk>/",
        views.RecipeDetail.as_view(),
        name="recipe",
    ),
    path(
        "recipes/api/v1/",
        views.RecipeListViewHomeApi.as_view(),
        name="api_v1",
    ),
    path(
        "recipes/api/v1/<int:pk>/",
        views.RecipeDetailAPI.as_view(),
        name="detail_api_v1",
    ),
    path("recipes/theory/", views.theory, name="theory"),
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
