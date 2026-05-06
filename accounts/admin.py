from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ['username', 'get_full_name', 'email', 'role', 'service', 'actif', 'date_joined']
    list_filter = ['role', 'actif', 'is_staff']
    search_fields = ['username', 'first_name', 'last_name', 'email']
    ordering = ['last_name', 'first_name']
    fieldsets = UserAdmin.fieldsets + (
        ('Informations BMO', {'fields': ('role', 'service', 'telephone', 'actif', 'avatar')}),
    )
