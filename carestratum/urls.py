"""
Root URL configuration for CareStratum.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as account_views

urlpatterns = [
    path('django-admin/', admin.site.urls),
    path('', include('accounts.urls')),
    path('admin-panel/', include('admin_panel.urls')),
    path('doctor/', include('doctors.urls')),
    path('patient/', include('patients.urls')),
    path('chatbot/', include('chatbot.urls')),
]

handler404 = 'accounts.views.page_not_found'

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
