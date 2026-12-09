from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import (
    get_object_or_404,
    render,
    redirect
)

from .forms import SolicitudSoporteForm
from .models import SolicitudSoporte


# Verificar permisos de soporte
def verificar_soporte(usuario):

    if usuario.is_superuser:
        return

    tiene_permiso = usuario.groups.filter(
        name__in=[
            'Soporte Técnico',
            'Soporte',
            'Administrador'
        ]
    ).exists()

    if not tiene_permiso:
        raise PermissionDenied(
            'No tienes permiso para administrar solicitudes.'
        )


# Verificar permisos de cliente
def verificar_cliente_soporte(usuario):

    if usuario.is_superuser:
        return

    grupos = set(
        usuario.groups.values_list(
            'name',
            flat=True
        )
    )

    # Bloquear roles administrativos de otras áreas
    if grupos & {'Marketing', 'Soporte Técnico', 'Soporte'}:
        raise PermissionDenied(
            'No tienes permiso para crear o consultar '
            'solicitudes como cliente.'
        )

    # Permitir clientes y administradores
    if 'Cliente' in grupos or 'Administrador' in grupos:
        return

    # Compatibilidad con cuentas de clientes sin grupo
    if not grupos and not usuario.is_staff:
        return

    raise PermissionDenied(
        'No tienes permiso para acceder a esta sección.'
    )


# Crear solicitud
@login_required
def crear_solicitud(request):

    verificar_cliente_soporte(request.user)

    if request.method == 'POST':

        form = SolicitudSoporteForm(
            request.POST
        )

        if form.is_valid():

            solicitud = form.save(
                commit=False
            )

            solicitud.usuario = request.user

            solicitud.save()

            messages.success(
                request,
                'Tu solicitud se envió correctamente.'
            )

            return redirect(
                'mis_solicitudes'
            )

    else:

        form = SolicitudSoporteForm()

    return render(
        request,
        'soporte/crear_solicitud.html',
        {
            'form': form
        }
    )


# Mis solicitudes
@login_required
def mis_solicitudes(request):

    verificar_cliente_soporte(request.user)

    solicitudes = SolicitudSoporte.objects.filter(
        usuario=request.user
    ).order_by('-fecha_creacion')

    return render(
        request,
        'soporte/mis_solicitudes.html',
        {
            'solicitudes': solicitudes
        }
    )


# Panel de Soporte Técnico
@login_required
def panel_soporte(request):

    verificar_soporte(request.user)

    solicitudes = SolicitudSoporte.objects.select_related(
        'usuario'
    ).order_by('-fecha_creacion')

    total_solicitudes = solicitudes.count()

    pendientes = solicitudes.filter(
        estado='pendiente'
    ).count()

    en_proceso = solicitudes.filter(
        estado='en_proceso'
    ).count()

    resueltas = solicitudes.filter(
        estado='resuelta'
    ).count()

    return render(
        request,
        'soporte/panel_soporte.html',
        {
            'solicitudes': solicitudes,
            'total_solicitudes': total_solicitudes,
            'pendientes': pendientes,
            'en_proceso': en_proceso,
            'resueltas': resueltas
        }
    )


# Atender solicitud
@login_required
def atender_solicitud(request, solicitud_id):

    verificar_soporte(request.user)

    solicitud = get_object_or_404(
        SolicitudSoporte.objects.select_related(
            'usuario'
        ),
        id=solicitud_id
    )

    if request.method == 'POST':

        estado = request.POST.get(
            'estado',
            ''
        )

        respuesta = request.POST.get(
            'respuesta',
            ''
        ).strip()

        estados_validos = [
            'pendiente',
            'en_proceso',
            'resuelta'
        ]

        # Validar estado
        if estado not in estados_validos:

            messages.error(
                request,
                'Selecciona un estado válido.'
            )

        # Validar respuesta al resolver
        elif estado == 'resuelta' and not respuesta:

            messages.error(
                request,
                'Debes escribir una respuesta antes '
                'de resolver la solicitud.'
            )

        else:

            solicitud.estado = estado
            solicitud.respuesta = respuesta

            solicitud.save(
                update_fields=[
                    'estado',
                    'respuesta'
                ]
            )

            messages.success(
                request,
                'La solicitud se actualizó correctamente.'
            )

            return redirect(
                'panel_soporte'
            )

    return render(
        request,
        'soporte/atender_solicitud.html',
        {
            'solicitud': solicitud,
            'estados': SolicitudSoporte.ESTADOS
        }
    )
