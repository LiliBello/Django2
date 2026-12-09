from django.conf import settings
from django.db import models


class Category(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Название категории'
    )

    class Meta:
        ordering = ['name']
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class DesignRequest(models.Model):

    STATUS_NEW = 'new'
    STATUS_ACCEPTED = 'accepted'
    STATUS_COMPLETED = 'completed'

    STATUS_CHOICES = [
        (STATUS_NEW, 'Новая'),
        (STATUS_ACCEPTED, 'Принято в работу'),
        (STATUS_COMPLETED, 'Выполнено'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='design_requests'
    )

    title = models.CharField(
        max_length=200,
        verbose_name='Название'
    )

    description = models.TextField(
        verbose_name='Описание'
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='requests',
        verbose_name='Категория'
    )

    image = models.ImageField(
        upload_to='request_images/',
        verbose_name='Фото помещения или план'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
        verbose_name='Статус'
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Дата создания'
    )

    admin_comment = models.TextField(
        blank=True,
        verbose_name='Комментарий администратора'
    )

    design_image = models.ImageField(
        upload_to='completed_designs/',
        blank=True,
        null=True,
        verbose_name='Готовый дизайн'
    )

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f'{self.title} ({self.get_status_display()})'