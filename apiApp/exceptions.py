from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    """
    Manejador global de excepciones para respuestas JSON estandarizadas y seguras.
    Evita filtrar detalles internos del servidor (stack traces) en errores 500.
    """
    response = exception_handler(exc, context)

    mensajes_por_codigo = {
        400: "Solicitud inválida. Revise los datos enviados en el cuerpo de la petición.",
        401: "No autenticado. Debe proporcionar un token JWT válido en la cabecera Authorization.",
        403: "Acceso denegado. Su perfil no cuenta con permisos para realizar esta acción.",
        404: "Recurso no encontrado en ArtistMusic.",
        405: "Método HTTP no permitido para este endpoint.",
        429: "Demasiadas peticiones realizadas. Intente nuevamente en unos minutos.",
    }

    if response is not None:
        codigo = response.status_code
        return Response(
            {
                "exito": False,
                "codigo_http": codigo,
                "mensaje": mensajes_por_codigo.get(codigo, "Error en la solicitud."),
                "detalle": response.data,
            },
            status=codigo,
        )

    # Captura segura de errores internos no controlados (500 Internal Server Error)
    return Response(
        {
            "exito": False,
            "codigo_http": status.HTTP_500_INTERNAL_SERVER_ERROR,
            "mensaje": "Error interno del servidor. Contacte al administrador de ArtistMusic.",
            "detalle": "Operación abortada por seguridad.",
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )