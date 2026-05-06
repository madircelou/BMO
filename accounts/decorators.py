from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def role_required(*roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect('accounts:login')
            if request.user.role not in roles and not request.user.is_superuser:
                messages.error(request, 'Vous n\'avez pas les permissions nécessaires.')
                return redirect('dashboard:index')
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


def admin_required(view_func):
    return role_required('ADMIN')(view_func)


def direction_required(view_func):
    return role_required('DIRECTION', 'ADMIN')(view_func)


def manager_required(view_func):
    return role_required('MANAGER', 'ADMIN')(view_func)
