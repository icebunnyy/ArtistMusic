from django.db import transaction
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from drf_spectacular.utils import extend_schema, extend_schema_view

from artistasApp.models import Artista, Album, Evento, HistorialMovimiento
from fansApp.models import Notificacion
from .permissions import EsAdminOLecturaUsuario, PermisoTransaccionEventos, es_administrador
from .serializers import (
    ArtistaAdminSerializer,
    ArtistaUsuarioSerializer,
    AlbumAdminSerializer,
    AlbumUsuarioSerializer,
    EventoAdminSerializer,
    EventoUsuarioSerializer,
    HistorialMovimientoSerializer,
)


@extend_schema_view(
    list=extend_schema(summary="Listar artistas (datos filtrados por rol)", tags=["Mantenedor 1 - Artistas"]),
    retrieve=extend_schema(summary="Obtener detalle de un artista", tags=["Mantenedor 1 - Artistas"]),
    create=extend_schema(summary="Registrar nuevo artista (Solo Admin)", tags=["Mantenedor 1 - Artistas"]),
    update=extend_schema(summary="Actualizar artista completo (Solo Admin)", tags=["Mantenedor 1 - Artistas"]),
    partial_update=extend_schema(summary="Actualizar parcialmente un artista (Solo Admin)", tags=["Mantenedor 1 - Artistas"]),
    destroy=extend_schema(summary="Eliminar artista (Solo Admin)", tags=["Mantenedor 1 - Artistas"]),
)
class ArtistaViewSet(viewsets.ModelViewSet):
    queryset = Artista.objects.all().order_by('nombre')
    permission_classes = [EsAdminOLecturaUsuario]

    def get_serializer_class(self):
        if es_administrador(self.request.user):
            return ArtistaAdminSerializer
        return ArtistaUsuarioSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        artista = serializer.save()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Creó el artista: {artista.nombre} (ID: {artista.id})"
        )
        return Response(
            {
                "exito": True,
                "mensaje": "Artista registrado correctamente.",
                "datos": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        artista = serializer.save()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Actualizó el artista: {artista.nombre}"
        )
        return Response(
            {
                "exito": True,
                "mensaje": "Artista actualizado correctamente.",
                "datos": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        nombre = instance.nombre
        instance.delete()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Eliminó el artista: {nombre}"
        )
        return Response(
            {
                "exito": True,
                "mensaje": f"El artista '{nombre}' fue eliminado correctamente.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema_view(
    list=extend_schema(summary="Listar álbumes (datos filtrados por rol)", tags=["Mantenedor 2 - Álbumes"]),
    retrieve=extend_schema(summary="Obtener detalle de un álbum", tags=["Mantenedor 2 - Álbumes"]),
    create=extend_schema(summary="Registrar nuevo álbum (Solo Admin)", tags=["Mantenedor 2 - Álbumes"]),
    update=extend_schema(summary="Actualizar álbum completo (Solo Admin)", tags=["Mantenedor 2 - Álbumes"]),
    partial_update=extend_schema(summary="Actualizar parcialmente un álbum (Solo Admin)", tags=["Mantenedor 2 - Álbumes"]),
    destroy=extend_schema(summary="Eliminar álbum (Solo Admin)", tags=["Mantenedor 2 - Álbumes"]),
)
class AlbumViewSet(viewsets.ModelViewSet):
    queryset = Album.objects.select_related('artista').all().order_by('-id')
    permission_classes = [EsAdminOLecturaUsuario]

    def get_serializer_class(self):
        if es_administrador(self.request.user):
            return AlbumAdminSerializer
        return AlbumUsuarioSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        album = serializer.save()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Creó el álbum '{album.titulo}' para {album.artista.nombre}"
        )
        return Response(
            {
                "exito": True,
                "mensaje": "Álbum registrado correctamente.",
                "datos": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        album = serializer.save()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Actualizó el álbum '{album.titulo}'"
        )
        return Response(
            {
                "exito": True,
                "mensaje": "Álbum actualizado correctamente.",
                "datos": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        titulo = instance.titulo
        instance.delete()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API] Eliminó el álbum '{titulo}'"
        )
        return Response(
            {
                "exito": True,
                "mensaje": f"El álbum '{titulo}' fue eliminado correctamente.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema_view(
    list=extend_schema(summary="Consultar eventos y giras", tags=["Transacción del Negocio - Eventos y Notificaciones"]),
    retrieve=extend_schema(summary="Obtener detalle de un evento", tags=["Transacción del Negocio - Eventos y Notificaciones"]),
    create=extend_schema(
        summary="Registrar evento y notificar automáticamente a fans seguidores",
        tags=["Transacción del Negocio - Eventos y Notificaciones"],
    ),
    update=extend_schema(
        summary="Modificar evento existente y alertar cambio a fans",
        tags=["Transacción del Negocio - Eventos y Notificaciones"],
    ),
    partial_update=extend_schema(
        summary="Actualizar parcialmente un evento",
        tags=["Transacción del Negocio - Eventos y Notificaciones"],
    ),
    destroy=extend_schema(
        summary="Cancelar/eliminar evento (Solo Admin)",
        tags=["Transacción del Negocio - Eventos y Notificaciones"],
    ),
)
class EventoTransaccionViewSet(viewsets.ModelViewSet):
    """
    Transacción de Negocio: Gestión integral de eventos/giras de un Artista.
    Al registrar o modificar un evento, se ejecuta una transacción atómica que:
    1. Guarda el evento asociado al Artista.
    2. Genera notificaciones automáticas para todos los Fans que siguen a ese Artista.
    3. Registra la trazabilidad en HistorialMovimiento.
    """
    queryset = Evento.objects.select_related('artista').all().order_by('-id')
    permission_classes = [PermisoTransaccionEventos]

    def get_serializer_class(self):
        if es_administrador(self.request.user):
            return EventoAdminSerializer
        return EventoUsuarioSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            evento = serializer.save()
            artista = evento.artista
            seguidores = artista.seguidores.select_related('usuario').all()

            notificaciones = [
                Notificacion(
                    usuario=perfil_fan.usuario,
                    mensaje=f"¡Nuevo concierto de {artista.nombre} en {evento.lugar} ({evento.ciudad}) el {evento.fecha}!",
                    enlace_destino=f"/artistas/detalle/{artista.id}/"
                )
                for perfil_fan in seguidores
            ]
            if notificaciones:
                Notificacion.objects.bulk_create(notificaciones)

            HistorialMovimiento.objects.create(
                usuario=request.user,
                accion=f"[API Transacción] Creó evento en {evento.lugar} para {artista.nombre} ({len(notificaciones)} fans notificados)"
            )

        return Response(
            {
                "exito": True,
                "mensaje": "Evento registrado y fans notificados exitosamente.",
                "fans_notificados": len(notificaciones),
                "datos": serializer.data,
            },
            status=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)

        with transaction.atomic():
            evento = serializer.save()
            artista = evento.artista
            seguidores = artista.seguidores.select_related('usuario').all()

            notificaciones = [
                Notificacion(
                    usuario=perfil_fan.usuario,
                    mensaje=f"Actualización de gira de {artista.nombre}: {evento.lugar} - Estado: {evento.estado}",
                    enlace_destino=f"/artistas/detalle/{artista.id}/"
                )
                for perfil_fan in seguidores
            ]
            if notificaciones:
                Notificacion.objects.bulk_create(notificaciones)

            HistorialMovimiento.objects.create(
                usuario=request.user,
                accion=f"[API Transacción] Modificó evento ID {evento.id} de {artista.nombre}"
            )

        return Response(
            {
                "exito": True,
                "mensaje": "Evento actualizado y seguidores notificados.",
                "fans_notificados": len(notificaciones),
                "datos": serializer.data,
            },
            status=status.HTTP_200_OK,
        )

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        info = f"{instance.lugar} ({instance.artista.nombre})"
        instance.delete()
        HistorialMovimiento.objects.create(
            usuario=request.user,
            accion=f"[API Transacción] Eliminó evento: {info}"
        )
        return Response(
            {
                "exito": True,
                "mensaje": f"El evento '{info}' ha sido eliminado del sistema.",
            },
            status=status.HTTP_200_OK,
        )


@extend_schema_view(
    list=extend_schema(summary="Consultar registro de auditoría (Solo Admin)", tags=["Auditoría - Administrador"]),
    retrieve=extend_schema(summary="Detalle de movimiento de auditoría", tags=["Auditoría - Administrador"]),
)
class AuditoriaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = HistorialMovimiento.objects.select_related('usuario').all().order_by('-fecha')
    serializer_class = HistorialMovimientoSerializer
    permission_classes = [IsAdminUser]