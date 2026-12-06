
from django.contrib import admin
from .models import ProjectRecord, Assignment, Submission


@admin.register(ProjectRecord)
class ProjectRecordAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'title',
        'student',
        'status',
        'created_at'
    )

    list_filter = ('status', 'created_at')

    search_fields = (
        'title',
        'student__student_id',
        'student__user__username'
    )


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'project',
        'mentor',
        'assigned_by',
        'is_active',
        'assigned_at'
    )

    list_filter = ('is_active', 'assigned_at')

    search_fields = (
        'project__title',
        'mentor__username'
    )


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'project',
        'version',
        'submitted_by',
        'status',
        'submitted_at'
    )

    list_filter = ('status', 'submitted_at')

    search_fields = (
        'project__title',
        'submitted_by__username'
    )
