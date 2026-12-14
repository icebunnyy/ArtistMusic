from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    ArtistaViewSet,
    AlbumViewSet,
    EventoTransaccionViewSet,
    AuditoriaViewSet,
)

router = DefaultRouter()
router.register(r'artistas', ArtistaViewSet, basename='api-artistas')
router.register(r'albumes', AlbumViewSet, basename='api-albumes')
router.register(r'eventos', EventoTransaccionViewSet, basename='api-eventos')
router.register(r'auditoria', AuditoriaViewSet, basename='api-auditoria')

urlpatterns = [
    path('', include(router.urls)),
]