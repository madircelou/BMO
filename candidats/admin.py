from django.contrib import admin
from .models import Candidat

@admin.register(Candidat)
class CandidatAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'statut', 'ville', 'experience', 'date_ajout']
    list_filter = ['statut', 'formations', 'vehicules', 'zones', 'mobilite_nationale']
    search_fields = ['nom', 'prenom', 'email', 'ville']
    filter_horizontal = ['formations', 'vehicules', 'zones']
