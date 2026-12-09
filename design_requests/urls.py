from django.urls import path
from . import views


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
