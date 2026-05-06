from django.urls import path
from . import views

app_name = 'france_travail'

urlpatterns = [
    path('offres/<int:pk>/', views.offres_view, name='offres'),
    path('api/', views.offres_api, name='api'),
]
