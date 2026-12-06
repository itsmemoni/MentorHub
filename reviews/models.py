
from django.db import models
from django.contrib.auth.models import User
from projects.models import Submission


class Review(models.Model):

    DECISION_CHOICES = [
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    submission = models.ForeignKey(
        Submission,
        on_delete=models.PROTECT,
        related_name='reviews'
    )

    mentor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='reviews_given'
    )

    comments = models.TextField()

    decision = models.CharField(
        max_length=20,
        choices=DECISION_CHOICES
    )

    reviewed_at = models.DateTimeField(auto_now_add=True)

    # Identifies the latest review for a submission
    is_current = models.BooleanField(default=True)

    class Meta:
        ordering = ['-reviewed_at']

        # Only one current review is allowed per submission
        constraints = [
            models.UniqueConstraint(
                fields=['submission'],
                condition=models.Q(is_current=True),
                name='one_current_review_per_submission'
            )
        ]

    def __str__(self):
        return f"{self.submission} - {self.decision}"


class AuditLog(models.Model):

    RESULT_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]

    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_actions'
    )

    action = models.CharField(max_length=100)

    entity_type = models.CharField(max_length=100)

    object_id = models.CharField(max_length=100)

    old_state = models.JSONField(default=dict, blank=True)

    new_state = models.JSONField(default=dict, blank=True)

    result = models.CharField(
        max_length=20,
        choices=RESULT_CHOICES,
        default='SUCCESS'
    )

    details = models.JSONField(default=dict, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']

    def __str__(self):
        return f"{self.action} - {self.timestamp}"
