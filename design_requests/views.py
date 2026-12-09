from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from .models import DesignRequest
from .forms import DesignRequestForm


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