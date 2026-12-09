from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import (
    Sum,
    Count,
    F,
    Value,
    DecimalField,
    ExpressionWrapper
)
from django.db.models.functions import Coalesce
from django.shortcuts import render

from pedidos.models import (
    Pedido,
    DetallePedido,
    DetalleCajaPedido
)


# Reporte de ventas
@login_required
def reporte_ventas(request):

    # Verificar permisos
    es_marketing = request.user.groups.filter(
        name='Marketing'
    ).exists()

    es_administrador = request.user.groups.filter(
        name='Administrador'
    ).exists()

    if not (
        request.user.is_superuser
        or es_marketing
        or es_administrador
    ):
        raise PermissionDenied(
            'No tienes permiso para consultar los reportes.'
        )

    # Pedidos válidos
    pedidos = Pedido.objects.filter(
        estado__in=[
            'confirmado',
            'enviado',
            'entregado'
        ]
    ).exclude(pago__estado__in=['cancelado', 'rechazado_prueba'])

    # Total de pedidos
    total_pedidos = pedidos.count()

    # Total de ventas
    total_ventas = pedidos.aggregate(
        total=Coalesce(
            Sum('total'),
            Value(
                Decimal('0.00'),
                output_field=DecimalField(
                    max_digits=14,
                    decimal_places=2
                )
            ),
            output_field=DecimalField(
                max_digits=14,
                decimal_places=2
            )
        )
    )['total']

    # Discos vendidos
    detalles_productos = DetallePedido.objects.filter(
        pedido__in=pedidos
    )

    productos_vendidos = detalles_productos.aggregate(
        total=Coalesce(
            Sum('cantidad'),
            0
        )
    )['total']

    # Ingresos por discos
    importe_producto = ExpressionWrapper(
        F('cantidad') * F('precio_unitario'),
        output_field=DecimalField(
            max_digits=14,
            decimal_places=2
        )
    )

    ingresos_productos = detalles_productos.aggregate(
        total=Coalesce(
            Sum(importe_producto),
            Value(
                Decimal('0.00'),
                output_field=DecimalField(
                    max_digits=14,
                    decimal_places=2
                )
            ),
            output_field=DecimalField(
                max_digits=14,
                decimal_places=2
            )
        )
    )['total']

    # Ventas por álbum
    ventas_por_producto = (
        detalles_productos
        .values(
            'producto_id',
            'producto__nombre',
            'producto__artista'
        )
        .annotate(
            unidades_vendidas=Sum('cantidad'),
            pedidos_distintos=Count(
                'pedido',
                distinct=True
            ),
            ingresos=Sum(importe_producto)
        )
        .order_by(
            '-unidades_vendidas',
            'producto__nombre',
            'producto_id'
        )
    )

    # Top 10 de discos más vendidos
    top_10_productos = ventas_por_producto[:10]

    # Cajas misteriosas vendidas
    detalles_cajas = DetalleCajaPedido.objects.filter(
        pedido__in=pedidos
    )

    cajas_vendidas = detalles_cajas.aggregate(
        total=Coalesce(
            Sum('cantidad'),
            0
        )
    )['total']

    # Ingresos por cajas
    importe_caja = ExpressionWrapper(
        F('cantidad') * F('precio_unitario'),
        output_field=DecimalField(
            max_digits=14,
            decimal_places=2
        )
    )

    ingresos_cajas = detalles_cajas.aggregate(
        total=Coalesce(
            Sum(importe_caja),
            Value(
                Decimal('0.00'),
                output_field=DecimalField(
                    max_digits=14,
                    decimal_places=2
                )
            ),
            output_field=DecimalField(
                max_digits=14,
                decimal_places=2
            )
        )
    )['total']

    # Ventas por caja misteriosa
    ventas_por_caja = (
        detalles_cajas
        .values(
            'caja_misteriosa_id',
            'caja_misteriosa__nombre',
            'caja_misteriosa__genero'
        )
        .annotate(
            unidades_vendidas=Sum('cantidad'),
            pedidos_distintos=Count(
                'pedido',
                distinct=True
            ),
            ingresos=Sum(importe_caja)
        )
        .order_by('-unidades_vendidas')
    )

    # Total de artículos vendidos
    articulos_vendidos = (
        productos_vendidos + cajas_vendidas
    )

    return render(
        request,
        'reportes/reporte_ventas.html',
        {
            'total_pedidos': total_pedidos,
            'total_ventas': total_ventas,

            'productos_vendidos': productos_vendidos,
            'ingresos_productos': ingresos_productos,
            'ventas_por_producto': ventas_por_producto,

            'top_10_productos': top_10_productos,

            'cajas_vendidas': cajas_vendidas,
            'ingresos_cajas': ingresos_cajas,
            'ventas_por_caja': ventas_por_caja,

            'articulos_vendidos': articulos_vendidos
        }
    )
