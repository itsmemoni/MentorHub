
from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.create_project, name='create_project'),

    path(
        'submit/<int:project_id>/',
        views.submit_project,
        name='submit_project'
    ),

    path(
        'assign-mentor/',
        views.assign_mentor,
        name='assign_mentor'
    ),
]
