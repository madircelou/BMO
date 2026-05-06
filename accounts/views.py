from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count
from .models import User
from .forms import LoginForm, UserCreateForm, UserUpdateForm, ProfileForm
from .decorators import admin_required


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if not user.actif:
            messages.error(request, 'Votre compte est désactivé. Contactez un administrateur.')
        else:
            login(request, user)
            messages.success(request, f'Bienvenue, {user.get_full_name()} !')
            return redirect(request.GET.get('next', 'dashboard:index'))
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    if request.method in ("GET", "POST"):
        logout(request)
    return redirect('accounts:login')


@login_required
def profile_view(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profil mis à jour avec succès.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
@admin_required
def user_list(request):
    users = User.objects.annotate(nb_demandes=Count('demandes')).order_by('last_name')
    return render(request, 'accounts/user_list.html', {'users': users})


@login_required
@admin_required
def user_create(request):
    form = UserCreateForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        messages.success(request, f'Utilisateur {user.get_full_name()} créé avec succès.')
        return redirect('accounts:user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Créer un utilisateur'})


@login_required
@admin_required
def user_update(request, pk):
    user = get_object_or_404(User, pk=pk)
    form = UserUpdateForm(request.POST or None, request.FILES or None, instance=user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Utilisateur {user.get_full_name()} mis à jour.')
        return redirect('accounts:user_list')
    return render(request, 'accounts/user_form.html', {'form': form, 'title': 'Modifier l\'utilisateur', 'user_obj': user})


@login_required
@admin_required
def user_toggle_active(request, pk):
    user = get_object_or_404(User, pk=pk)
    user.actif = not user.actif
    user.save()
    status = 'activé' if user.actif else 'désactivé'
    messages.success(request, f'Compte de {user.get_full_name()} {status}.')
    return redirect('accounts:user_list')
