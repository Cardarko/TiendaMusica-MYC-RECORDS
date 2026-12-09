from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.utils import timezone

from carrito.models import Carrito, DetalleCarrito
from productos.models import Producto, CajaMisteriosa
from usuarios.decorators import solo_compras

from .models import (
    Pedido,
    DetallePedido,
    DetalleCajaPedido,
    DiscoSorpresa,
    Envio,
    Pago
)

from .forms import CheckoutForm, GestionEnvioForm
from .asignacion import asignar_discos


# Confirmar pedido
@solo_compras
@require_POST
def confirmar_pedido(request):

    formulario = CheckoutForm(request.POST)

    # Validar formulario
    if not formulario.is_valid():

        for campo, errores in formulario.errors.items():

            if campo == '__all__':
                nombre_campo = 'Formulario'
            else:
                nombre_campo = (
                    formulario.fields[campo].label
                    or campo
                )

            for error in errores:

                messages.error(
                    request,
                    f'{nombre_campo}: {error}'
                )

        return redirect('ver_carrito')

    direccion = formulario.cleaned_data['direccion_entrega']
    metodo_pago = formulario.cleaned_data['metodo_pago']

    with transaction.atomic():

        # Consultar carrito
        carrito = Carrito.objects.filter(
            usuario=request.user
        ).first()

        if carrito is None:

            messages.warning(
                request,
                'No tienes artículos en tu carrito.'
            )

            return redirect('ver_carrito')

        detalles = list(
            DetalleCarrito.objects.select_for_update()
            .filter(carrito=carrito)
            .order_by('id')
        )

        if not detalles:

            messages.warning(
                request,
                'Tu carrito está vacío.'
            )

            return redirect('ver_carrito')

        # Separar discos y cajas
        detalles_productos = [
            detalle
            for detalle in detalles
            if detalle.producto_id is not None
        ]

        detalles_cajas = [
            detalle
            for detalle in detalles
            if detalle.caja_misteriosa_id is not None
        ]

        # Consultar cajas
        ids_cajas = [
            detalle.caja_misteriosa_id
            for detalle in detalles_cajas
        ]

        cajas = {
            caja.id: caja
            for caja in CajaMisteriosa.objects
            .select_for_update()
            .filter(id__in=ids_cajas)
            .order_by('id')
        }

        # Productos disponibles para cajas
        opciones_cajas = {}

        ids_productos = {
            detalle.producto_id
            for detalle in detalles_productos
        }

        for caja in cajas.values():

            opciones = list(
                caja.productos_posibles.values_list(
                    'id',
                    flat=True
                )
            )

            opciones_cajas[caja.id] = opciones

            ids_productos.update(opciones)

        # Bloquear inventario
        productos = {
            producto.id: producto
            for producto in Producto.objects
            .select_for_update()
            .filter(id__in=ids_productos)
            .order_by('id')
        }

        existencias = {
            producto.id: producto.cantidad
            for producto in productos.values()
        }

        total = Decimal('0.00')

        precios_productos = {}
        precios_cajas = {}
        solicitudes_cajas = []

        # Validar discos normales
        for detalle in detalles_productos:

            producto = productos.get(
                detalle.producto_id
            )

            if (
                producto is None
                or producto.estado.strip().casefold() == 'oculto'
            ):

                messages.error(
                    request,
                    'Uno de los discos ya no está disponible.'
                )

                return redirect('ver_carrito')

            if (
                detalle.cantidad <= 0
                or detalle.cantidad > existencias[producto.id]
            ):

                messages.error(
                    request,
                    f'No hay suficientes existencias de '
                    f'{producto.nombre}. '
                    f'Disponibles: {existencias[producto.id]}.'
                )

                return redirect('ver_carrito')

            precio_unitario = producto.precio_final()

            precios_productos[detalle.id] = precio_unitario

            total += precio_unitario * detalle.cantidad

            existencias[producto.id] -= detalle.cantidad

        # Validar cajas misteriosas
        for detalle in detalles_cajas:

            caja = cajas.get(
                detalle.caja_misteriosa_id
            )

            if (
                caja is None
                or not caja.activa
                or detalle.cantidad <= 0
                or detalle.cantidad > caja.cantidad
            ):

                messages.error(
                    request,
                    'Una caja misteriosa no está disponible '
                    'o no tiene suficientes existencias.'
                )

                return redirect('ver_carrito')

            if caja.cantidad_discos <= 0:

                messages.error(
                    request,
                    'La caja misteriosa no tiene una '
                    'cantidad de discos válida.'
                )

                return redirect('ver_carrito')

            # Obtener discos asociados
            opciones = opciones_cajas.get(
                caja.id,
                []
            )

            # Validar modalidad de caja
            if caja.tipo == 'genero':

                genero_caja = caja.genero.strip().casefold()

                if not genero_caja:

                    messages.error(
                        request,
                        f'La caja {caja.nombre} no tiene '
                        f'un género musical configurado.'
                    )

                    return redirect('ver_carrito')

                # Discos visibles del género elegido
                opciones_validas = [
                    producto_id
                    for producto_id in opciones
                    if (
                        producto_id in productos
                        and productos[producto_id].estado
                        .strip().casefold() != 'oculto'
                        and productos[producto_id].genero
                        .strip().casefold() == genero_caja
                    )
                ]

            elif caja.tipo == 'aleatoria':

                # Discos visibles de diferentes géneros
                opciones_validas = [
                    producto_id
                    for producto_id in opciones
                    if (
                        producto_id in productos
                        and productos[producto_id].estado
                        .strip().casefold() != 'oculto'
                    )
                ]

            else:

                messages.error(
                    request,
                    f'La caja {caja.nombre} tiene '
                    f'una modalidad no válida.'
                )

                return redirect('ver_carrito')

            # Verificar discos posibles
            if not opciones_validas:

                messages.error(
                    request,
                    f'La caja {caja.nombre} no tiene '
                    f'discos disponibles para su modalidad.'
                )

                return redirect('ver_carrito')

            # Verificar variedad suficiente
            if len(opciones_validas) < caja.cantidad_discos:

                messages.error(
                    request,
                    f'La caja {caja.nombre} necesita '
                    f'al menos {caja.cantidad_discos} '
                    f'discos diferentes configurados.'
                )

                return redirect('ver_carrito')

            precios_cajas[detalle.id] = caja.precio

            total += caja.precio * detalle.cantidad

            solicitudes_cajas.append((
                detalle.id, detalle.cantidad, caja.cantidad_discos, opciones_validas
            ))

        discos_asignados = asignar_discos(solicitudes_cajas, existencias)
        if discos_asignados is None:
            messages.error(request, 'No hay suficientes discos para preparar las cajas.')
            return redirect('ver_carrito')

        for asignaciones in discos_asignados.values():
            for _, discos in asignaciones:
                for producto_id in discos:
                    existencias[producto_id] -= 1

        # Crear pedido
        pedido = Pedido.objects.create(
            usuario=request.user,
            total=total,
            estado='confirmado'
        )

        # Registrar envío
        Envio.objects.create(
            pedido=pedido,
            direccion_entrega=direccion,
            estado='pendiente'
        )

        # Registrar pago de prueba
        Pago.objects.create(
            pedido=pedido,
            metodo_pago=metodo_pago,
            estado='aprobado_prueba',
            monto=total
        )

        # Guardar discos comprados
        for detalle in detalles_productos:

            producto = productos[
                detalle.producto_id
            ]

            DetallePedido.objects.create(
                pedido=pedido,
                producto=producto,
                cantidad=detalle.cantidad,
                precio_unitario=precios_productos[
                    detalle.id
                ]
            )

        # Guardar cajas compradas
        for detalle in detalles_cajas:

            caja = cajas[
                detalle.caja_misteriosa_id
            ]

            detalle_caja = DetalleCajaPedido.objects.create(
                pedido=pedido,
                caja_misteriosa=caja,
                cantidad=detalle.cantidad,
                precio_unitario=precios_cajas[
                    detalle.id
                ]
            )

            # Registrar discos sorpresa
            for numero_caja, discos in discos_asignados[
                detalle.id
            ]:

                for producto_id in discos:

                    DiscoSorpresa.objects.create(
                        detalle_caja=detalle_caja,
                        producto=productos[producto_id],
                        numero_caja=numero_caja
                    )

            # Descontar inventario de cajas
            caja.cantidad -= detalle.cantidad

            caja.save(
                update_fields=['cantidad']
            )

        # Descontar inventario de discos
        for producto_id, cantidad_final in existencias.items():

            producto = productos[
                producto_id
            ]

            if producto.cantidad != cantidad_final:

                producto.cantidad = cantidad_final

                producto.save(
                    update_fields=['cantidad']
                )

        # Vaciar carrito
        DetalleCarrito.objects.filter(
            carrito=carrito
        ).delete()

    messages.success(
        request,
        'Tu pedido se registró correctamente.'
    )

    return redirect(
        'detalle_pedido',
        pedido_id=pedido.id
    )


# Detalle del pedido
@login_required
def detalle_pedido(request, pedido_id):

    pedido = get_object_or_404(
        Pedido,
        id=pedido_id,
        usuario=request.user
    )

    detalles = pedido.detalles.select_related(
        'producto'
    ).all()

    cajas_compradas = pedido.cajas_compradas.select_related(
        'caja_misteriosa'
    ).prefetch_related(
        'discos_sorpresa__producto'
    )

    envio = Envio.objects.filter(
        pedido=pedido
    ).first()

    pago = Pago.objects.filter(
        pedido=pedido
    ).first()

    return render(
        request,
        'pedidos/detalle_pedido.html',
        {
            'pedido': pedido,
            'detalles': detalles,
            'cajas_compradas': cajas_compradas,
            'envio': envio,
            'pago': pago
        }
    )


# Historial de pedidos
@login_required
def historial_pedidos(request):

    pedidos = Pedido.objects.filter(
        usuario=request.user
    ).prefetch_related(
        'detalles__producto',
        'cajas_compradas__caja_misteriosa',
        'cajas_compradas__discos_sorpresa__producto',
        'pago'
    ).order_by('-fecha_pedido')

    return render(
        request,
        'pedidos/historial.html',
        {
            'pedidos': pedidos
        }
    )


# Gestión de pedidos
@staff_member_required
def gestionar_pedidos(request):

    pedidos = Pedido.objects.select_related(
        'usuario',
        'envio',
        'pago'
    ).order_by('-fecha_pedido')

    return render(
        request,
        'pedidos/gestionar_pedidos.html',
        {
            'pedidos': pedidos
        }
    )


# Gestión de envíos
@staff_member_required
def gestionar_envios(request):

    envios = Envio.objects.select_related(
        'pedido',
        'pedido__usuario'
    ).order_by('-pedido__fecha_pedido')

    return render(
        request,
        'pedidos/gestionar_envios.html',
        {
            'envios': envios
        }
    )


# Editar envío
@staff_member_required
def editar_envio(request, envio_id):

    envio = get_object_or_404(
        Envio.objects.select_related('pedido'),
        id=envio_id
    )

    if envio.pedido.estado == 'cancelado':

        messages.error(
            request,
            'No se puede modificar un pedido cancelado.'
        )

        return redirect('gestionar_envios')

    if request.method == 'POST':

        formulario = GestionEnvioForm(
            request.POST,
            instance=envio
        )

        if formulario.is_valid():

            with transaction.atomic():

                envio = formulario.save(commit=False)

                if envio.estado in ['enviado', 'entregado']:

                    if envio.fecha_envio is None:
                        envio.fecha_envio = timezone.now()

                else:

                    envio.fecha_envio = None

                envio.save()

                pedido = envio.pedido

                if envio.estado == 'enviado':

                    pedido.estado = 'enviado'

                elif envio.estado == 'entregado':

                    pedido.estado = 'entregado'

                else:

                    pedido.estado = 'confirmado'

                pedido.save(update_fields=['estado'])

            messages.success(
                request,
                'El envío se actualizó correctamente.'
            )

            return redirect('gestionar_envios')

    else:

        formulario = GestionEnvioForm(instance=envio)

    return render(
        request,
        'pedidos/editar_envio.html',
        {
            'formulario': formulario,
            'envio': envio
        }
    )
