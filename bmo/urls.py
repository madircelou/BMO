from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('dashboard/', include('dashboard.urls', namespace='dashboard')),
    path('demandes/', include('demandes.urls', namespace='demandes')),
    path('documents/', include('documents.urls', namespace='documents')),
    path('scraping/', include('scraping.urls', namespace='scraping')),
    path('france-travail/', include('france_travail.urls', namespace='france_travail')),
    path('candidats/', include('candidats.urls', namespace='candidats')),
    path('', include('dashboard.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "BMO - Administration"
admin.site.site_title = "BMO Admin"
admin.site.index_title = "Gestion des Besoins en Main d'Œuvre"
