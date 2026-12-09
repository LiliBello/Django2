from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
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
    item = get_object_or_404(DesignRequest, pk=pk)

    if request.method == 'POST':
        new_status = request.POST.get('status')

        valid_statuses = dict(DesignRequest.STATUS_CHOICES)

        if new_status in valid_statuses:
            item.status = new_status
            item.admin_comment = request.POST.get(
                'admin_comment', ''
            )

            if 'design_image' in request.FILES:
                item.design_image = request.FILES['design_image']

            item.save()

            messages.success(request, 'Заявка обновлена.')
        else:
            messages.error(request, 'Недопустимый статус.')

    return redirect('admin_requests')