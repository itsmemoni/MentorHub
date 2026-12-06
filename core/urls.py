
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Student Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),

    # Mentor Dashboard
    path('mentor-dashboard/', views.mentor_dashboard, name='mentor_dashboard'),
    path('mentor/projects/', views.mentor_projects, name='mentor_projects'),
    path('mentor/submissions/', views.mentor_submissions, name='mentor_submissions'),
    path('mentor/reviews/', views.mentor_reviews, name='mentor_reviews'),

    path(
        'mentor/review/<int:submission_id>/',
        views.review_submission,
        name='review_submission'
    ),

    # Coordinator Dashboard
    path('coordinator-dashboard/', views.coordinator_dashboard, name='coordinator_dashboard'),

    # Admin Dashboard
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-projects/', views.admin_projects, name='admin_projects'),
    path('admin-monitoring/', views.admin_monitoring, name='admin_monitoring'),
]
