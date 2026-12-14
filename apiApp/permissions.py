from rest_framework import permissions


def es_administrador(user):
    if not user or not user.is_authenticated:
        return False
    return user.is_superuser or user.groups.filter(name='Administrador').exists()


class EsAdminOLecturaUsuario(permissions.BasePermission):
    """
    - Perfil Administrador: acceso total (GET, POST, PUT, PATCH, DELETE).
    - Perfil Usuario / Artista autenticado: solo lectura (GET) en mantenedores protegidos.
    """
    message = "Solo el perfil Administrador puede crear, modificar o eliminar este recurso."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        return es_administrador(request.user)


class PermisoTransaccionEventos(permissions.BasePermission):
    """
    Control de acceso para la Transacción del Negocio (Eventos/Giras):
    - Todos los usuarios autenticados pueden consultar (GET).
    - Administradores y Artistas pueden registrar (POST) y actualizar (PUT/PATCH) eventos.
    - Solo el Administrador puede eliminar (DELETE) eventos.
    """
    message = "No tiene permisos suficientes para ejecutar esta operación en la transacción de eventos."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False

        if request.method in permissions.SAFE_METHODS:
            return True

        if request.method in ('POST', 'PUT', 'PATCH'):
            return es_administrador(user) or user.groups.filter(name='Artista').exists()

        if request.method == 'DELETE':
            return es_administrador(user)

        return False