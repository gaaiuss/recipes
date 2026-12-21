from typing import TYPE_CHECKING, Any

from django.contrib.auth.models import User
from django.contrib.contenttypes.fields import GenericRelation
from django.db import models
from django.db.models import F, Value
from django.db.models.functions import Concat
from django.urls import reverse
from django.utils.text import slugify

from tag.models import Tag

if TYPE_CHECKING:
    from django.db.models import QuerySet


class Category(models.Model):
    name = models.CharField(max_length=65)

    def __str__(self) -> str:
        return self.name


class RecipeManager(models.Manager):
    # Here we are creating a method to get all the published recipes without
    # the need to filter it inside the views manually.
    def get_published(self) -> QuerySet[Any, Any]:
        return (
            self.filter(is_published=True)
            .annotate(
                author_full_name=Concat(
                    F("author__first_name"),
                    Value("  "),
                    F("author__last_name"),
                    Value("("),
                    F("author__username"),
                    Value(")"),
                ),
            )
            .order_by("-id")
        )


class Recipe(models.Model):
    title = models.CharField(max_length=65)
    description = models.CharField(max_length=165)
    slug = models.SlugField(unique=True)
    preparation_time = models.PositiveIntegerField()
    preparation_time_unit = models.CharField(max_length=65)
    servings = models.PositiveIntegerField()
    servings_unit = models.CharField(max_length=65)
    preparation_steps = models.TextField()
    preparation_steps_is_html = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_published = models.BooleanField(default=False)
    cover = models.ImageField(
        upload_to="recipes/covers/%Y/%m/%d/",
        blank=True,
        default="",
    )
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True)
    author = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    # Generict relation using our new tag app.
    tags = GenericRelation(
        Tag,
        # This means that we can access any recipe by its tag
        related_query_name="recipes",
    )

    # Here we have our own query manager
    objects = RecipeManager()

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs) -> None:  # type: ignore  # noqa: ANN002, ANN003
        if not self.slug:
            self.slug = slugify(self.title)

        return super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        return reverse("recipes:recipe", args=(self.id,))  # type: ignore
