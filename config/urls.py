from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from portfolio import views
from .admin import custom_admin_site

urlpatterns = [
    path('admin/', custom_admin_site.urls),  # Use custom admin
    path('', views.home, name='home'),
    path('contact/', views.contact_submit, name='contact_submit'),
    path('download-cv/', views.download_cv, name='download_cv'),
    path('api/analytics/', views.update_analytics, name='update_analytics'),
    path('api/mpesa/', views.initiate_mpesa_payment, name='initiate_mpesa'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)