from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        (
            'Дополнительные данные',
            {'fields': ('full_name',)}
        ),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            'Дополнительные данные',
            {'fields': ('full_name', 'email')}
        ),
    )

    list_display = (
        'username',
        'email',
        'full_name',
        'is_staff'
    )