
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from projects.models import ProjectRecord, Submission, Assignment
from reviews.models import Review, AuditLog
from django.contrib.auth.models import User
from accounts.models import UserProfile


def home(request):
    return render(request, 'core/home.html')


@login_required(login_url='login')
def dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role == 'STUDENT':

            student_profile = request.user.student_profile

            projects = ProjectRecord.objects.filter(
                student=student_profile
            ).order_by('-created_at')

            submissions = Submission.objects.filter(
                project__student=student_profile
            ).select_related(
                'project'
            ).prefetch_related(
                'reviews',
                'reviews__mentor'
            ).order_by('-submitted_at')

            total_projects = projects.count()
            total_submissions = submissions.count()

            pending_submissions = submissions.filter(
                status='PENDING'
            ).count()

            return render(
                request,
                'core/dashboard.html',
                {
                    'projects': projects,
                    'submissions': submissions,
                    'total_projects': total_projects,
                    'total_submissions': total_submissions,
                    'pending_submissions': pending_submissions,
                }
            )

    except AttributeError:
        pass

    return redirect('login')


@login_required(login_url='login')
def mentor_dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role == 'MENTOR':
            return render(request, 'core/mentor_dashboard.html')
    except AttributeError:
        pass

    return redirect('login')


@login_required(login_url='login')
def coordinator_dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role == 'COORDINATOR':

            projects = ProjectRecord.objects.select_related(
                'student',
                'student__user'
            ).order_by('-created_at')

            submissions = Submission.objects.select_related(
                'project',
                'project__student',
                'project__student__user',
                'submitted_by'
            ).order_by('-submitted_at')

            total_projects = projects.count()
            total_submissions = submissions.count()

            pending_submissions = submissions.filter(
                status='PENDING'
            ).count()

            accepted_submissions = submissions.filter(
                status='ACCEPTED'
            ).count()

            rejected_submissions = submissions.filter(
                status='REJECTED'
            ).count()

            return render(
                request,
                'core/coordinator_dashboard.html',
                {
                    'projects': projects,
                    'submissions': submissions,
                    'total_projects': total_projects,
                    'total_submissions': total_submissions,
                    'pending_submissions': pending_submissions,
                    'accepted_submissions': accepted_submissions,
                    'rejected_submissions': rejected_submissions,
                }
            )

    except AttributeError:
        pass

    return redirect('login')


@login_required(login_url='login')
def admin_dashboard(request):

    if request.user.is_superuser or (
        hasattr(request.user, 'profile')
        and request.user.profile.role == 'ADMIN'
    ):

        total_users = User.objects.count()

        total_students = UserProfile.objects.filter(
            role='STUDENT'
        ).count()

        total_mentors = UserProfile.objects.filter(
            role='MENTOR'
        ).count()

        total_coordinators = UserProfile.objects.filter(
            role='COORDINATOR'
        ).count()

        return render(
            request,
            'core/admin_dashboard.html',
            {
                'total_users': total_users,
                'total_students': total_students,
                'total_mentors': total_mentors,
                'total_coordinators': total_coordinators,
            }
        )

    return redirect('login')


@login_required(login_url='login')
def mentor_projects(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role != 'MENTOR':
            return redirect('login')
    except AttributeError:
        return redirect('login')

    assignments = Assignment.objects.filter(
        mentor=request.user,
        is_active=True
    ).select_related(
        'project',
        'project__student',
        'project__student__user'
    )

    return render(
        request,
        'core/mentor_projects.html',
        {'assignments': assignments}
    )


@login_required(login_url='login')
def mentor_submissions(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role != 'MENTOR':
            return redirect('login')
    except AttributeError:
        return redirect('login')

    submissions = Submission.objects.filter(
        project__assignments__mentor=request.user,
        project__assignments__is_active=True
    ).select_related(
        'project',
        'project__student',
        'submitted_by'
    ).distinct().order_by('-submitted_at')

    return render(
        request,
        'core/mentor_submissions.html',
        {'submissions': submissions}
    )


@login_required(login_url='login')
def mentor_reviews(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role != 'MENTOR':
            return redirect('login')
    except AttributeError:
        return redirect('login')

    reviews = Review.objects.filter(
        submission__project__assignments__mentor=request.user,
        submission__project__assignments__is_active=True
    ).select_related(
        'submission',
        'submission__project',
        'mentor'
    ).distinct()

    return render(
        request,
        'core/mentor_reviews.html',
        {'reviews': reviews}
    )


@login_required(login_url='login')
def review_submission(request, submission_id):

    if request.method != 'POST':
        return redirect('mentor_submissions')

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    try:
        if request.user.profile.role != 'MENTOR':
            return redirect('login')
    except AttributeError:
        return redirect('login')

    decision = request.POST.get('decision')
    comments = request.POST.get('comments', '').strip()

    if decision not in ['ACCEPTED', 'REJECTED']:
        messages.error(request, 'Invalid review decision.')
        return redirect('mentor_submissions')

    if not comments:
        messages.error(request, 'Please enter review comments.')
        return redirect('mentor_submissions')

    with transaction.atomic():

        submission = get_object_or_404(
            Submission.objects.select_for_update().filter(
                project__assignments__mentor=request.user,
                project__assignments__is_active=True
            ).distinct(),
            id=submission_id
        )

        # Step 11.11: Prevent duplicate current reviews
        if Review.objects.filter(
            submission=submission,
            is_current=True
        ).exists():

            messages.error(
                request,
                'This submission has already been reviewed.'
            )

            return redirect('mentor_submissions')

        old_status = submission.status

        review = Review.objects.create(
            submission=submission,
            mentor=request.user,
            comments=comments,
            decision=decision
        )

        submission.status = decision
        submission.save(update_fields=['status'])

        project = submission.project
        old_project_status = project.status

        if decision == 'ACCEPTED':
            project.status = 'APPROVED'
            action_name = 'SUBMISSION_ACCEPTED'
        else:
            project.status = 'REJECTED'
            action_name = 'SUBMISSION_REJECTED'

        project.save(update_fields=['status', 'updated_at'])

        # Record the review action in the audit log
        AuditLog.objects.create(
            actor=request.user,
            action=action_name,
            entity_type='Submission',
            object_id=str(submission.id),
            old_state={
                'submission_status': old_status,
                'project_status': old_project_status
            },
            new_state={
                'submission_status': decision,
                'project_status': project.status
            },
            result='SUCCESS',
            details={
                'mentor_comments': comments,
                'review_id': review.id,
                'project_title': project.title
            }
        )

    messages.success(
        request,
        'Submission review saved successfully!'
    )

    return redirect('mentor_submissions')


@login_required(login_url='login')
def admin_projects(request):

    # Check administrator permission
    if not request.user.is_superuser:
        try:
            if request.user.profile.role != 'ADMIN':
                return redirect('login')
        except AttributeError:
            return redirect('login')

    # Retrieve all student projects
    projects = ProjectRecord.objects.select_related(
        'student',
        'student__user'
    ).prefetch_related(
        'submissions'
    ).order_by('-created_at')

    # Calculate project statistics
    total_projects = projects.count()
    total_submissions = Submission.objects.count()

    return render(
        request,
        'core/admin_projects.html',
        {
            'projects': projects,
            'total_projects': total_projects,
            'total_submissions': total_submissions,
        }
    )


@login_required(login_url='login')
def admin_monitoring(request):

    # Check administrator permission
    if not request.user.is_superuser:
        try:
            if request.user.profile.role != 'ADMIN':
                return redirect('login')
        except AttributeError:
            return redirect('login')

    # User statistics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    inactive_users = User.objects.filter(is_active=False).count()

    total_students = UserProfile.objects.filter(
        role='STUDENT'
    ).count()

    total_mentors = UserProfile.objects.filter(
        role='MENTOR'
    ).count()

    total_coordinators = UserProfile.objects.filter(
        role='COORDINATOR'
    ).count()

    # Project and submission statistics
    total_projects = ProjectRecord.objects.count()
    total_submissions = Submission.objects.count()

    pending_submissions = Submission.objects.filter(
        status='PENDING'
    ).count()

    accepted_submissions = Submission.objects.filter(
        status='ACCEPTED'
    ).count()

    rejected_submissions = Submission.objects.filter(
        status='REJECTED'
    ).count()

    # Recent recorded system activities
    recent_activities = AuditLog.objects.select_related(
        'actor'
    ).order_by('-timestamp')[:20]

    return render(
        request,
        'core/admin_monitoring.html',
        {
            'total_users': total_users,
            'active_users': active_users,
            'inactive_users': inactive_users,
            'total_students': total_students,
            'total_mentors': total_mentors,
            'total_coordinators': total_coordinators,
            'total_projects': total_projects,
            'total_submissions': total_submissions,
            'pending_submissions': pending_submissions,
            'accepted_submissions': accepted_submissions,
            'rejected_submissions': rejected_submissions,
            'recent_activities': recent_activities,
        }
    )
