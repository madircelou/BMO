from django.urls import path
from . import views

app_name = 'scraping'

urlpatterns = [
    path('benchmark/<int:pk>/', views.benchmark_view, name='benchmark'),
    path('api/', views.scrape_api, name='api'),
]
