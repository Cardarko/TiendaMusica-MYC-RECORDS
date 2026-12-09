from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied


# Permisos para realizar compras
def solo_compras(vista):

    @login_required
    @wraps(vista)
    def protegida(request, *args, **kwargs):

        usuario = request.user

        # Administradores y personal de la tienda
        if usuario.is_superuser or usuario.is_staff:
            raise PermissionDenied(
                'Los administradores no pueden realizar compras.'
            )

        grupos = set(
            usuario.groups.values_list('name', flat=True)
        )

        # Roles sin permiso de compra
        if (
            'Administrador' in grupos
            or 'Marketing' in grupos
            or 'Soporte Técnico' in grupos
            or 'Soporte' in grupos
        ):
            raise PermissionDenied(
                'Tu rol no tiene permiso para realizar compras.'
            )

        # Clientes registrados
        if 'Cliente' in grupos:
            return vista(request, *args, **kwargs)

        # Compatibilidad con clientes anteriores
        if not grupos:
            return vista(request, *args, **kwargs)

        raise PermissionDenied(
            'No tienes permiso para acceder al carrito.'
        )

    return protegida
