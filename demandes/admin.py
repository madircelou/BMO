from django.contrib import admin
from .models import Demande, HistoriqueDemande, Vehicule, Formation, Societe, ZoneGeographique, ChampDynamique, ValeurChampDynamique


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type', 'actif']
    list_filter = ['actif', 'type']
    search_fields = ['nom']


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'type', 'actif']
    list_filter = ['actif', 'type']
    search_fields = ['nom']


@admin.register(Societe)
class SocieteAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code', 'actif']
    list_filter = ['actif']
    search_fields = ['nom', 'code']


@admin.register(ZoneGeographique)
class ZoneGeographiqueAdmin(admin.ModelAdmin):
    list_display = ['nom']
    search_fields = ['nom']


class HistoriqueInline(admin.TabularInline):
    model = HistoriqueDemande
    extra = 0
    readonly_fields = ['date', 'utilisateur', 'action', 'ancien_statut', 'nouveau_statut', 'commentaire']
    can_delete = False


@admin.register(Demande)
class DemandeAdmin(admin.ModelAdmin):
    list_display = ['reference', 'manager', 'societe', 'type_contrat', 'statut', 'date_creation', 'date_demarrage']
    list_filter = ['statut', 'type_contrat', 'societe']
    search_fields = ['reference', 'manager__username', 'lieu_prise_service']
    readonly_fields = ['reference', 'date_creation', 'date_modification']
    inlines = [HistoriqueInline]
    date_hierarchy = 'date_creation'


@admin.register(ChampDynamique)
class ChampDynamiqueAdmin(admin.ModelAdmin):
    list_display = ['label', 'type_champ', 'type_contrat', 'obligatoire', 'ordre', 'actif']
    list_filter = ['type_contrat', 'type_champ', 'actif']
    list_editable = ['ordre', 'actif']
