from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    full_name = models.CharField(
        max_length=150,
        verbose_name='ФИО'
    )
    email = models.EmailField(
        unique=True,
        blank=True,
        null=True,
        verbose_name='Email'
    )

    REQUIRED_FIELDS = ['email', 'full_name']

    def __str__(self):
        return self.username
