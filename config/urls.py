from django.contrib import admin
from django.urls import path, include
from django.shortcuts import render
from django.conf import settings
from django.conf.urls.static import static

# Importaciones para JWT y Swagger/OpenAPI
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)


def home_general(request):
    return render(request, 'core/index_general.html')


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home_general, name='home'),             # La raíz general
    # Rutas globales y autenticación Web (coreApp)
    path('', include('coreApp.urls')),
    # Catálogo público y panel del artista Web (artistasApp)
    path('artistas/', include('artistasApp.urls')),
    # Panel exclusivo de administración Web (panelAdminApp)
    path('panel-admin/', include('panelAdminApp.urls')),
    path('fans/', include('fansApp.urls')),

    # ==========================================================================
    # RUTAS API RESTFUL, JWT Y SWAGGER (EVA 4)
    # ==========================================================================
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/', include('apiApp.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.BASE_DIR / 'static')
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)