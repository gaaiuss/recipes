from django.conf import settings
from django.conf.urls.static import static
from django.urls import path

from recipes import views

app_name = "recipes"

# More specific above, more variable bellow.
urlpatterns = [
    path("", views.RecipeListViewHome.as_view(), name="home"),
    path("recipes/search/", views.RecipeListViewSearch.as_view(), name="search"),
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
]

urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
