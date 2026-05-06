from django.urls import path
from . import views

app_name = 'candidats'

urlpatterns = [
    path('', views.candidat_list, name='list'),
    path('nouveau/', views.candidat_create, name='create'),
    path('<int:pk>/', views.candidat_detail, name='detail'),
    path('<int:pk>/modifier/', views.candidat_update, name='update'),
    path('<int:pk>/supprimer/', views.candidat_delete, name='delete'),
    path('matching/<int:pk>/', views.matching_demande, name='matching'),
]
