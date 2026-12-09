from decimal import Decimal

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from pedidos.forms import CheckoutForm
from productos.models import Producto, CajaMisteriosa
from usuarios.decorators import solo_compras

from .models import Carrito, DetalleCarrito


def _articulo_visible(articulo):
    if isinstance(articulo, Producto):
        return articulo.estado.strip().casefold() != 'oculto'
    return articulo.activa


def _agregar_articulo(request, articulo, campo):
    if not _articulo_visible(articulo):
        messages.error(request, f'{articulo.nombre} ya no está disponible.')
    elif articulo.cantidad <= 0:
        messages.error(request, f'{articulo.nombre} está agotado.')
    else:
        carrito, _ = Carrito.objects.get_or_create(usuario=request.user)
        detalle, creado = DetalleCarrito.objects.get_or_create(
            carrito=carrito, **{campo: articulo}, defaults={'cantidad': 0}
        )
        if detalle.cantidad < articulo.cantidad:
            detalle.cantidad += 1
            detalle.save(update_fields=['cantidad'])
            messages.success(request, f'{articulo.nombre} se agregó al carrito.')
        else:
            if creado:
                detalle.delete()
            messages.warning(request, f'Solo hay {articulo.cantidad} unidades de {articulo.nombre}.')
    return redirect('lista_productos')


@solo_compras
@require_POST
def agregar_carrito(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    return _agregar_articulo(request, producto, 'producto')


@solo_compras
@require_POST
def agregar_caja_carrito(request, caja_id):
    caja = get_object_or_404(CajaMisteriosa, id=caja_id)
    return _agregar_articulo(request, caja, 'caja_misteriosa')


# Ver carrito
@solo_compras
def ver_carrito(request):

    carrito, _ = Carrito.objects.get_or_create(
        usuario=request.user
    )

    detalles = list(
        DetalleCarrito.objects.filter(
            carrito=carrito
        ).select_related(
            'producto',
            'producto__promocion',
            'caja_misteriosa'
        )
    )

    total = sum(
        (detalle.subtotal() for detalle in detalles),
        Decimal('0.00')
    )

    formulario_envio = CheckoutForm()

    return render(
        request,
        'carrito/ver_carrito.html',
        {
            'detalles': detalles,
            'total': total,
            'formulario_envio': formulario_envio
        }
    )


# Aumentar cantidad
@solo_compras
@require_POST
def aumentar_cantidad(request, detalle_id):

    detalle = get_object_or_404(
        DetalleCarrito.objects.select_related(
            'producto',
            'caja_misteriosa'
        ),
        id=detalle_id,
        carrito__usuario=request.user
    )

    articulo = detalle.producto or detalle.caja_misteriosa
    nombre = articulo.nombre
    if not _articulo_visible(articulo):
        messages.error(request, f'{nombre} ya no está disponible.')
        return redirect('ver_carrito')
    cantidad_disponible = articulo.cantidad

    if detalle.cantidad < cantidad_disponible:

        detalle.cantidad += 1
        detalle.save()

    else:

        if cantidad_disponible == 0:

            messages.error(
                request,
                f'Lo sentimos, {nombre} está agotado.'
            )

        else:

            messages.warning(
                request,
                f'No hay suficientes existencias de {nombre}. '
                f'Solamente tenemos {cantidad_disponible} disponibles.'
            )

    return redirect('ver_carrito')


# Disminuir cantidad
@solo_compras
@require_POST
def disminuir_cantidad(request, detalle_id):

    detalle = get_object_or_404(
        DetalleCarrito,
        id=detalle_id,
        carrito__usuario=request.user
    )

    if detalle.cantidad > 1:

        detalle.cantidad -= 1
        detalle.save()

    else:

        detalle.delete()

    return redirect('ver_carrito')


# Eliminar artículo
@solo_compras
@require_POST
def eliminar_carrito(request, detalle_id):

    detalle = get_object_or_404(
        DetalleCarrito,
        id=detalle_id,
        carrito__usuario=request.user
    )

    detalle.delete()

    messages.success(
        request,
        'El artículo se eliminó del carrito.'
    )

    return redirect('ver_carrito')
