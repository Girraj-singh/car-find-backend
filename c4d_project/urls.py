"""C4D URL Configuration"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/',    include('accounts.urls.auth_urls')),
    path('api/users/',   include('accounts.urls.user_urls')),
    path('api/cars/',    include('cars.urls')),
    path('api/admin/',   include('core.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
