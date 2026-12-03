from django.contrib.auth.models import AbstractUser
from django.db import models


class CustomUser(AbstractUser):
    """Represent an application user with a full name."""

    fullname = models.CharField(max_length=150)

    def __str__(self):
        return self.fullname
