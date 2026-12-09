from django.contrib import admin

from .models import Category, DesignRequest


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):

    list_display = ('name',)
    search_fields = ('name',)


@admin.register(DesignRequest)
class DesignRequestAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'user',
        'category',
        'status',
        'created_at'
    )

    readonly_fields = ('status',)

    list_filter = (
        'status',
        'category',
        'created_at'
    )

    search_fields = (
        'title',
        'description',
        'user__username'
    )