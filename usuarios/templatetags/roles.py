
from django import template

register = template.Library()


# Obtener rol del usuario
@register.simple_tag
def obtener_rol(usuario):

    if not usuario.is_authenticated:
        return 'invitado'

    if usuario.is_superuser:
        return 'administrador'

    grupos = set(
        usuario.groups.values_list('name', flat=True)
    )

    if 'Administrador' in grupos:
        return 'administrador'

    if 'Marketing' in grupos:
        return 'marketing'

    if grupos & {'Soporte Técnico', 'Soporte'}:
        return 'soporte'

    if 'Cliente' in grupos:
        return 'cliente'

    # Clientes antiguos sin grupo
    if not grupos and not usuario.is_staff:
        return 'cliente'

    return 'sin_rol'
