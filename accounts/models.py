from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_CHOICES = [
        ('MANAGER', 'Manager'),
        ('DIRECTION', 'Direction'),
        ('ADMIN', 'Administrateur'),
        ('RH', 'Service RH'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='MANAGER', verbose_name='Rôle')
    telephone = models.CharField(max_length=20, blank=True, verbose_name='Téléphone')
    service = models.CharField(max_length=100, blank=True, verbose_name='Service')
    actif = models.BooleanField(default=True, verbose_name='Compte actif')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    class Meta:
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.get_role_display()})"

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username

    @property
    def is_manager(self):
        return self.role == 'MANAGER'

    @property
    def is_direction(self):
        return self.role == 'DIRECTION'

    @property
    def is_admin_bmo(self):
        return self.role == 'ADMIN'

    @property
    def is_rh(self):
        return self.role == 'RH'

    @property
    def can_validate(self):
        return self.role in ['DIRECTION', 'ADMIN']

    @property
    def can_create(self):
        return self.role in ['MANAGER', 'ADMIN']
