from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.index, name='index'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('analytics/', views.analytics, name='analytics'),
    # Chart.js API endpoints
    path('api/chart/evolution/', views.api_chart_evolution, name='api_evolution'),
    path('api/chart/societe/', views.api_chart_societe, name='api_societe'),
    path('api/chart/contrat/', views.api_chart_contrat, name='api_contrat'),
    path('api/chart/statut/', views.api_chart_statut, name='api_statut'),
    path('api/chart/delais/', views.api_chart_delais, name='api_delais'),
]
