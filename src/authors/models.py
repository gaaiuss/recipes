from django.contrib.auth import get_user_model
from django.db import models

User = get_user_model()


class Profile(models.Model):
    authors = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(default="", blank=True)

    def __str__(self) -> str:
        return self.bio
