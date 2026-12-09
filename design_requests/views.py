from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from PIL import Image, UnidentifiedImageError
from django.contrib.auth.decorators import user_passes_test
def is_admin(user): return user.is_authenticated and user.is_staff
from .models import DesignRequest, Category
from .forms import DesignRequestForm, CategoryForm


def home(request):

    completed = (
        DesignRequest.objects
        .filter(status=DesignRequest.STATUS_COMPLETED)
        .select_related('category')
        .order_by('-created_at')[:4]
    )

    accepted_count = DesignRequest.objects.filter(
        status=DesignRequest.STATUS_ACCEPTED
    ).count()

    return render(
        request,
        'design_requests/home.html',
        {
            'completed': completed,
            'accepted_count': accepted_count
        }
    )


@login_required
def create_request(request):

    if request.method == 'POST':

        form = DesignRequestForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            item = form.save(commit=False)
            item.user = request.user
            item.save()

            messages.success(
                request,
                'Заявка успешно создана.'
            )

            return redirect('my_requests')

    else:
        form = DesignRequestForm()

    return render(
        request,
        'design_requests/create_request.html',
        {'form': form}
    )


@login_required
def my_requests(request):

    items = (
        DesignRequest.objects
        .filter(user=request.user)
        .select_related('category')
    )

    status = request.GET.get('status', '')

    valid_statuses = {
        choice[0]
        for choice in DesignRequest.STATUS_CHOICES
    }

    if status in valid_statuses:
        items = items.filter(status=status)
    else:
        status = ''

    return render(
        request,
        'design_requests/my_requests.html',
        {
            'requests': items,
            'selected_status': status
        }
    )


@login_required
def delete_request(request, pk):

    item = get_object_or_404(
        DesignRequest,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':

        if item.status != DesignRequest.STATUS_NEW:

            messages.error(
                request,
                'Можно удалить только заявку со статусом «Новая».'
            )

        else:

            item.delete()

            messages.success(
                request,
                'Заявка удалена.'
            )

        return redirect('my_requests')

    return redirect('my_requests')

@user_passes_test(is_admin, login_url='login')
def manage_categories(request):

    if request.method == 'POST':

        form = CategoryForm(request.POST)

        if form.is_valid():

            form.save()

            messages.success(
                request,
                'Категория добавлена.'
            )

            return redirect('categories')

    else:
        form = CategoryForm()

    categories = Category.objects.all()

    return render(
        request,
        'design_requests/categories.html',
        {
            'form': form,
            'categories': categories
        }
    )


@user_passes_test(is_admin, login_url='login')
def delete_category(request, pk):

    category = get_object_or_404(
        Category,
        pk=pk
    )

    if request.method == 'POST':

        category.delete()

        messages.success(
            request,
            'Категория и связанные с ней заявки удалены.'
        )

    return redirect('categories')

@user_passes_test(is_admin, login_url='login')
def admin_requests(request):
    items = (
        DesignRequest.objects
        .select_related('category', 'user')
        .order_by('-created_at')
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
