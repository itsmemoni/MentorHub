
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.db import transaction
from django.db.models import Max

from .forms import ProjectCreateForm, SubmissionForm
from .models import ProjectRecord, Submission, Assignment
from reviews.models import AuditLog


# ==========================================
# STUDENT: CREATE PROJECT
# ==========================================

@login_required(login_url='login')
def create_project(request):

    if request.method == 'POST':

        form = ProjectCreateForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                project = form.save(commit=False)
                project.student = request.user.student_profile
                project.save()

                # Record project creation
                AuditLog.objects.create(
                    actor=request.user,
                    action='PROJECT_CREATED',
                    entity_type='Project',
                    object_id=str(project.id),
                    old_state={},
                    new_state={
                        'title': project.title,
                        'status': project.status,
                    },
                    result='SUCCESS',
                    details={
                        'message': 'Student created a new project.'
                    }
                )

            messages.success(
                request,
                'Project created successfully!'
            )

            return redirect('dashboard')

    else:
        form = ProjectCreateForm()

    return render(
        request,
        'projects/create_project.html',
        {
            'form': form
        }
    )


# ==========================================
# STUDENT: SUBMIT PROJECT
# ==========================================

@login_required(login_url='login')
def submit_project(request, project_id):

    student_profile = request.user.student_profile

    project = get_object_or_404(
        ProjectRecord,
        id=project_id,
        student=student_profile
    )

    if request.method == 'POST':

        form = SubmissionForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():

            with transaction.atomic():

                submission = form.save(commit=False)

                submission.project = project
                submission.submitted_by = request.user

                latest_version = Submission.objects.filter(
                    project=project
                ).aggregate(Max('version'))['version__max']

                submission.version = (latest_version or 0) + 1

                submission.save()

                # Record submission creation
                AuditLog.objects.create(
                    actor=request.user,
                    action='SUBMISSION_CREATED',
                    entity_type='Submission',
                    object_id=str(submission.id),
                    old_state={},
                    new_state={
                        'project_title': project.title,
                        'version': submission.version,
                        'status': submission.status,
                    },
                    result='SUCCESS',
                    details={
                        'message': 'Student submitted a project update.',
                        'project_id': project.id,
                    }
                )

            messages.success(
                request,
                'Project submitted successfully!'
            )

            return redirect('dashboard')

    else:
        form = SubmissionForm()

    return render(
        request,
        'projects/submit_project.html',
        {
            'form': form,
            'project': project
        }
    )


# ==========================================
# COORDINATOR: ASSIGN MENTOR
# ==========================================

@login_required(login_url='login')
def assign_mentor(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role != 'COORDINATOR':
            return redirect('login')
    except AttributeError:
        return redirect('login')

    projects = ProjectRecord.objects.select_related(
        'student',
        'student__user'
    ).order_by('-created_at')

    mentors = User.objects.filter(
        profile__role='MENTOR'
    ).order_by('username')

    if request.method == 'POST':

        project_id = request.POST.get('project')
        mentor_id = request.POST.get('mentor')

        project = get_object_or_404(
            ProjectRecord,
            id=project_id
        )

        mentor = get_object_or_404(
            User,
            id=mentor_id,
            profile__role='MENTOR'
        )

        with transaction.atomic():

            # Get previous active assignments
            previous_assignments = Assignment.objects.filter(
                project=project,
                is_active=True
            ).select_related('mentor')

            previous_mentors = [
                assignment.mentor.username
                for assignment in previous_assignments
            ]

            # Deactivate previous assignments
            Assignment.objects.filter(
                project=project,
                is_active=True
            ).update(is_active=False)

            # Create new assignment
            assignment = Assignment.objects.create(
                project=project,
                mentor=mentor,
                assigned_by=request.user
            )

            # Record mentor assignment
            AuditLog.objects.create(
                actor=request.user,
                action='MENTOR_ASSIGNED',
                entity_type='Assignment',
                object_id=str(assignment.id),
                old_state={
                    'previous_mentors': previous_mentors,
                },
                new_state={
                    'project_title': project.title,
                    'mentor': mentor.username,
                },
                result='SUCCESS',
                details={
                    'message': 'Coordinator assigned a mentor to a project.',
                    'project_id': project.id,
                }
            )

        messages.success(
            request,
            'Mentor assigned successfully!'
        )

        return redirect('assign_mentor')

    assignments = Assignment.objects.filter(
        is_active=True
    ).select_related(
        'project',
        'project__student',
        'mentor',
        'assigned_by'
    )

    return render(
        request,
        'projects/assign_mentor.html',
        {
            'projects': projects,
            'mentors': mentors,
            'assignments': assignments,
        }
    )
