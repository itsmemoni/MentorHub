
from django.contrib import admin
from .models import Review, AuditLog


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'submission',
        'mentor',
        'decision',
        'reviewed_at'
    )

    list_filter = ('decision', 'reviewed_at')

    search_fields = (
        'mentor__username',
        'comments'
    )


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'actor',
        'action',
        'entity_type',
        'object_id',
        'result',
        'timestamp'
    )

    list_filter = ('result', 'action', 'timestamp')

    search_fields = (
        'actor__username',
        'action',
        'entity_type',
        'object_id'
    )

    readonly_fields = (
        'actor',
        'action',
        'entity_type',
        'object_id',
        'old_state',
        'new_state',
        'result',
        'details',
        'timestamp'
    )
