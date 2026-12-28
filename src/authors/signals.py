from typing import Any

from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from authors.models import Profile

# This is a trick to use the User model if you made alterations on the
# Django user model standard.
User = get_user_model()


# This is the signal that will be sent when a Author profile is saved (post_save)
# method. Basically to connect the User to the post_save method.
@receiver(post_save, sender=User)
def create_profile(
    sender: object,  # The user model  # noqa: ARG001
    instance: object,  # Is the User instance that have been just created
    created: bool,  # Tells if the User instance has just been created
    # Args and kwargs for a receiver must receive them
    *args: Any,  # noqa: ARG001
    **kwargs: Any,  # noqa: ARG001
) -> None:
    # If the User has just been created and not just updated
    if created:
        profile = Profile.objects.create(author=instance)
        profile.save()
