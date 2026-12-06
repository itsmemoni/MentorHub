
from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Admin User Management
    path('users/', views.admin_users, name='admin_users'),
    path('users/add/', views.admin_create_user, name='admin_create_user'),
    path(
    'users/toggle-status/<int:user_id>/',
    views.toggle_user_status,
    name='toggle_user_status'
),
]
