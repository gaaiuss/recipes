import string
from collections.abc import Iterable
from random import SystemRandom

from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils.text import slugify


# This model is meant to represent a generic relation between the other apps.
class Tag(models.Model):
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)

    # ------------ Here starts the field for the generic relation ------------

    # The relation in this case means that the Tag app will be separated from
    # the rest of the application, so we need to bind another Django model to
    # stablish this non binded relation, in this case the `ContentType` model.

    # This is the non binded model that we want to fit in here
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)

    # This is the row id of the model described above.
    object_id = models.CharField()

    # The field that represents the generic relation that knows the above fields
    # (content_type and object_id).
    content_object = GenericForeignKey("content_type", "object_id")

    def __str__(self) -> str:
        return super().__str__()

    def save(
        self,
        *,
        force_insert: bool = ...,
        force_update: bool = ...,
        using: str | None = ...,
        update_fields: Iterable[str] | None = ...,
    ) -> None:
        if not self.slug:
            random_letters = "".join(
                SystemRandom().choices(
                    string.ascii_letters + string.digits,
                    k=5,
                ),
            )

            self.slug = slugify(f"{self.name}-{random_letters}")

        return super().save(
            force_insert=force_insert,
            force_update=force_update,
            using=using,
            update_fields=update_fields,
        )
