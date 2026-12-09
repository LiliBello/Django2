from django.urls import path
from . import views
from django.contrib.auth.decorators import user_passes_test
from .forms import CategoryForm
from .models import Category
from PIL import Image, UnidentifiedImageError


urlpatterns = [
    path('', views.home, name='home'),

    path(
        'requests/create/',
        views.create_request,
        name='create_request'
    ),

    path(
        'requests/my/',
        views.my_requests,
        name='my_requests'
    ),

    path(
        'requests/<int:pk>/delete/',
        views.delete_request,
        name='delete_request'
    ),
]

def is_admin(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(is_admin, login_url='login')
def admin_requests(request):

    items = (
        DesignRequest.objects
        .select_related('user', 'category')
        .all()
    )

    return render(
        request,
        'design_requests/admin_requests.html',
        {'requests': items}
    )


@user_passes_test(is_admin, login_url='login')
def change_status(request, pk):

    item = get_object_or_404(
        DesignRequest,
        pk=pk
    )

    if request.method != 'POST':
        return redirect('admin_requests')

    if item.status != DesignRequest.STATUS_NEW:

        messages.error(
            request,
            'Статус этой заявки уже изменён.'
        )

        return redirect('admin_requests')

    new_status = request.POST.get('status')

    if new_status == DesignRequest.STATUS_ACCEPTED:

        comment = request.POST.get(
            'admin_comment',
            ''
        ).strip()

        if not comment:

            messages.error(
                request,
                'Для принятия заявки в работу укажите комментарий.'
            )

        else:

            item.status = DesignRequest.STATUS_ACCEPTED
            item.admin_comment = comment

            item.save(
                update_fields=['status', 'admin_comment']
            )

            messages.success(
                request,
                'Заявка принята в работу.'
            )

    elif new_status == DesignRequest.STATUS_COMPLETED:

        design_image = request.FILES.get('design_image')

        if not design_image:

            messages.error(
                request,
                'Для завершения заявки прикрепите изображение дизайна.'
            )

        elif design_image.size > 2 * 1024 * 1024:

            messages.error(
                request,
                'Изображение не должно превышать 2 МБ.'
            )

        else:

            try:

                picture = Image.open(design_image)
                picture.verify()

                if picture.format not in {'JPEG', 'PNG', 'BMP'}:
                    raise ValueError('Недопустимый формат')

                design_image.seek(0)

                item.status = DesignRequest.STATUS_COMPLETED
                item.design_image = design_image

                item.save(
                    update_fields=['status', 'design_image']
                )

                messages.success(
                    request,
                    'Заявка отмечена как выполненная.'
                )

            except (
                UnidentifiedImageError,
                OSError,
                ValueError
            ):

                messages.error(
                    request,
                    'Загрузите корректное изображение JPG, PNG или BMP.'
                )

    else:

        messages.error(
            request,
            'Выбран неизвестный статус.'
        )

    return redirect('admin_requests')


urlpatterns = [
    path('', views.home, name='home'),

    path(
        'requests/create/',
        views.create_request,
        name='create_request'
    ),

    path(
        'requests/my/',
        views.my_requests,
        name='my_requests'
    ),

    path(
        'requests/<int:pk>/delete/',
        views.delete_request,
        name='delete_request'
    ),

    path(
        'superadmin/requests/',
        views.admin_requests,
        name='admin_requests'
    ),

    path(
        'superadmin/requests/<int:pk>/status/',
        views.change_status,
        name='change_status'
    ),

    path(
        'superadmin/categories/',
        views.manage_categories,
        name='categories'
    ),

    path(
        'superadmin/categories/<int:pk>/delete/',
        views.delete_category,
        name='delete_category'
    ),
]