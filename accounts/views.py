
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User

from .forms import UserCreateForm
from .models import UserProfile
from reviews.models import AuditLog


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            if user.is_superuser:
                return redirect('admin_dashboard')

            try:
                role = user.profile.role

                if role == 'STUDENT':
                    return redirect('dashboard')

                elif role == 'MENTOR':
                    return redirect('mentor_dashboard')

                elif role == 'COORDINATOR':
                    return redirect('coordinator_dashboard')

                elif role == 'ADMIN':
                    return redirect('admin_dashboard')

                else:
                    messages.error(request, 'Invalid user role.')

            except AttributeError:
                messages.error(request, 'User role is not configured.')

            logout(request)
            return redirect('login')

        else:
            messages.error(request, 'Invalid username or password.')

    return render(request, 'accounts/login.html')


def logout_view(request):
    if request.method == 'POST':
        logout(request)

    return redirect('login')


@login_required(login_url='login')
def admin_users(request):

    if not request.user.is_superuser:
        try:
            if request.user.profile.role != 'ADMIN':
                return redirect('login')
        except AttributeError:
            return redirect('login')

    users = User.objects.select_related(
        'profile'
    ).order_by('-date_joined')

    return render(
        request,
        'accounts/admin_users.html',
        {'users': users}
    )


@login_required(login_url='login')
def admin_create_user(request):

    if not request.user.is_superuser:
        try:
            if request.user.profile.role != 'ADMIN':
                return redirect('login')
        except AttributeError:
            return redirect('login')

    if request.method == 'POST':
        form = UserCreateForm(request.POST)

        if form.is_valid():

            # Create the new user
            new_user = form.save()

            # Get the assigned role
            role = new_user.profile.role

            # Record the activity
            AuditLog.objects.create(
                actor=request.user,
                action='USER_CREATED',
                entity_type='User',
                object_id=str(new_user.id),
                old_state={},
                new_state={
                    'username': new_user.username,
                    'role': role,
                },
                result='SUCCESS',
                details={
                    'message': 'Administrator created a new user account.'
                }
            )

            messages.success(
                request,
                'New user created successfully!'
            )

            return redirect('admin_users')

    else:
        form = UserCreateForm()

    return render(
        request,
        'accounts/create_user.html',
        {'form': form}
    )


@login_required(login_url='login')
def toggle_user_status(request, user_id):

    # Only allow POST requests
    if request.method != 'POST':
        return redirect('admin_users')

    # Check administrator permission
    if not request.user.is_superuser:
        try:
            if request.user.profile.role != 'ADMIN':
                return redirect('login')
        except AttributeError:
            return redirect('login')

    # Find the selected user
    target_user = get_object_or_404(User, id=user_id)

    # Prevent changing your own account
    if target_user.id == request.user.id:
        messages.error(
            request,
            'You cannot change your own account status.'
        )
        return redirect('admin_users')

    # Protect superuser accounts
    if target_user.is_superuser:
        messages.error(
            request,
            'Superuser accounts cannot be changed here.'
        )
        return redirect('admin_users')

    # Store the previous account status
    old_status = target_user.is_active

    # Activate or deactivate the account
    target_user.is_active = not target_user.is_active
    target_user.save(update_fields=['is_active'])

    # Determine the activity name
    if target_user.is_active:
        action_name = 'USER_ACTIVATED'
        status_message = 'activated'
    else:
        action_name = 'USER_DEACTIVATED'
        status_message = 'deactivated'

    # Record the activity
    AuditLog.objects.create(
        actor=request.user,
        action=action_name,
        entity_type='User',
        object_id=str(target_user.id),
        old_state={
            'is_active': old_status,
        },
        new_state={
            'is_active': target_user.is_active,
            'username': target_user.username,
        },
        result='SUCCESS',
        details={
            'message': f'Administrator {status_message} a user account.'
        }
    )

    messages.success(
        request,
        f'{target_user.username} account {status_message} successfully.'
    )

    return redirect('admin_users')
