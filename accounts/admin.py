
from django.contrib import admin
from .models import UserProfile, StudentProfile


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):

    list_display = ('user', 'role', 'created_at')

    list_filter = ('role',)

    search_fields = ('user__username', 'user__email')


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):

    list_display = (
        'student_id',
        'user',
        'department',
        'batch',
        'created_at'
    )

    search_fields = (
        'student_id',
        'user__username',
        'department'
    )

    list_filter = ('department', 'batch')
