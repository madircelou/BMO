from django.urls import path
from . import views

app_name = 'documents'

urlpatterns = [
    path('<int:pk>/word/', views.download_word, name='word'),
    path('<int:pk>/pdf/', views.download_pdf, name='pdf'),
]
