# ===== d_link/urls.py =====
from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.admin_panel, name='admin_panel'),
    path('download/<str:token>/', views.download_file, name='download_file'),
    path('page/<str:token>/', views.download_page, name='download_page'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)