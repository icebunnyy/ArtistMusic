from rest_framework import serializers
from artistasApp.models import Artista, Album, Evento, HistorialMovimiento
from fansApp.models import Notificacion


# ==============================================================================
# MANTENEDOR N° 1: ARTISTA (Serializers diferenciados Admin vs Usuario)
# ==============================================================================

class ArtistaAdminSerializer(serializers.ModelSerializer):
    """Serializer completo para Perfil Administrador: incluye datos privados y métricas."""
    usuario_username = serializers.CharField(source='usuario.username', read_only=True, default=None)
    usuario_email = serializers.EmailField(source='usuario.email', read_only=True, default=None)
    total_seguidores = serializers.SerializerMethodField()
    total_albumes = serializers.SerializerMethodField()

    class Meta:
        model = Artista
        fields = [
            'id',
            'usuario',
            'usuario_username',
            'usuario_email',
            'nombre',
            'genero',
            'tag_color',
            'imagen',
            'imagen_url',
            'oyentes_mensuales',
            'pais',
            'biografia',
            'total_seguidores',
            'total_albumes',
        ]

    def get_total_seguidores(self, obj):
        return obj.seguidores.count()

    def get_total_albumes(self, obj):
        return obj.albumes_set.count()

    def validate_id(self, value):
        if ' ' in value:
            raise serializers.ValidationError("El ID del artista no debe contener espacios (ej: 'bad-bunny').")
        return value.lower().strip()


class ArtistaUsuarioSerializer(serializers.ModelSerializer):
    """Serializer público para Perfil Usuario: oculta usuario interno y correo privado."""
    class Meta:
        model = Artista
        fields = [
            'id',
            'nombre',
            'genero',
            'tag_color',
            'imagen_url',
            'oyentes_mensuales',
            'pais',
            'biografia',
        ]


# ==============================================================================
# MANTENEDOR N° 2: ÁLBUM (Serializers diferenciados Admin vs Usuario)
# ==============================================================================

class AlbumAdminSerializer(serializers.ModelSerializer):
    """Serializer completo para Perfil Administrador."""
    artista_nombre = serializers.CharField(source='artista.nombre', read_only=True)
    cantidad_guardados = serializers.SerializerMethodField()

    class Meta:
        model = Album
        fields = [
            'id',
            'artista',
            'artista_nombre',
            'titulo',
            'lanzamiento',
            'portada',
            'portada_url',
            'canciones',
            'cantidad_guardados',
        ]

    def get_cantidad_guardados(self, obj):
        return obj.guardados_por.count()

    def validate_titulo(self, value):
        if len(value.strip()) < 2:
            raise serializers.ValidationError("El título del álbum debe tener al menos 2 caracteres.")
        return value.strip()


class AlbumUsuarioSerializer(serializers.ModelSerializer):
    """Serializer operacional para Perfil Usuario: oculta métricas internas."""
    artista_nombre = serializers.CharField(source='artista.nombre', read_only=True)

    class Meta:
        model = Album
        fields = [
            'id',
            'artista',
            'artista_nombre',
            'titulo',
            'lanzamiento',
            'portada_url',
            'canciones',
        ]


# ==============================================================================
# TRANSACCIÓN DEL NEGOCIO: EVENTOS / GIRAS Y NOTIFICACIÓN A FANS
# ==============================================================================

class EventoAdminSerializer(serializers.ModelSerializer):
    """Serializer completo para Administrador con detalle de fans notificados."""
    artista_nombre = serializers.CharField(source='artista.nombre', read_only=True)
    fans_seguidores_activos = serializers.SerializerMethodField()

    class Meta:
        model = Evento
        fields = [
            'id',
            'artista',
            'artista_nombre',
            'lugar',
            'ciudad',
            'fecha',
            'estado',
            'fans_seguidores_activos',
        ]

    def get_fans_seguidores_activos(self, obj):
        return obj.artista.seguidores.count()

    def validate_lugar(self, value):
        if not value or len(value.strip()) < 3:
            raise serializers.ValidationError("Debe especificar un recinto o lugar válido para el evento.")
        return value.strip()


class EventoUsuarioSerializer(serializers.ModelSerializer):
    """Serializer operacional para Perfil Usuario."""
    artista_nombre = serializers.CharField(source='artista.nombre', read_only=True)

    class Meta:
        model = Evento
        fields = [
            'id',
            'artista',
            'artista_nombre',
            'lugar',
            'ciudad',
            'fecha',
            'estado',
        ]


# ==============================================================================
# AUDITORÍA (SOLO ADMINISTRADOR)
# ==============================================================================

class HistorialMovimientoSerializer(serializers.ModelSerializer):
    usuario_username = serializers.CharField(source='usuario.username', read_only=True)

    class Meta:
        model = HistorialMovimiento
        fields = ['id', 'usuario_username', 'accion', 'fecha']