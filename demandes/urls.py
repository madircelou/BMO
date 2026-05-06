from django.urls import path
from . import views

app_name = 'demandes'

urlpatterns = [
    path('', views.demande_list, name='list'),
    path('create/', views.demande_create, name='create'),
    path('<int:pk>/', views.demande_detail, name='detail'),
    path('<int:pk>/edit/', views.demande_update, name='update'),
    path('<int:pk>/submit/', views.demande_submit, name='submit'),
    path('<int:pk>/validate/', views.demande_validate, name='validate'),
    path('<int:pk>/delete/', views.demande_delete, name='delete'),
]
