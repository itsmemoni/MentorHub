
from django.db import models
from django.contrib.auth.models import User
from accounts.models import StudentProfile


class ProjectRecord(models.Model):

    STATUS_CHOICES = [
        ('CREATED', 'Created'),
        ('IN_PROGRESS', 'In Progress'),
        ('SUBMITTED', 'Submitted'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name='projects'
    )

    title = models.CharField(max_length=200)

    description = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='CREATED'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Assignment(models.Model):

    project = models.ForeignKey(
        ProjectRecord,
        on_delete=models.CASCADE,
        related_name='assignments'
    )

    mentor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='mentor_assignments'
    )

    assigned_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='created_assignments'
    )

    assigned_at = models.DateTimeField(auto_now_add=True)

    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['project'],
                condition=models.Q(is_active=True),
                name='one_active_assignment_per_project'
            )
        ]

    def __str__(self):
        return f"{self.project.title} - {self.mentor.username}"


class Submission(models.Model):

    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('REJECTED', 'Rejected'),
    ]

    project = models.ForeignKey(
        ProjectRecord,
        on_delete=models.CASCADE,
        related_name='submissions'
    )

    submitted_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='submissions'
    )

    version = models.PositiveIntegerField()

    description = models.TextField()

    file = models.FileField(
        upload_to='submissions/',
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-submitted_at']
        constraints = [
            models.UniqueConstraint(
                fields=['project', 'version'],
                name='unique_project_submission_version'
            )
        ]

    def __str__(self):
        return f"{self.project.title} - Version {self.version}"
