from django.contrib import admin

from .models import (
    Pedido,
    DetallePedido,
    DetalleCajaPedido,
    DiscoSorpresa,
    Envio,
    Pago
)


# Discos comprados
class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    can_delete = False

    readonly_fields = (
        'producto',
        'cantidad',
        'precio_unitario',
        'subtotal'
    )

    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


# Cajas misteriosas compradas
class DetalleCajaPedidoInline(admin.TabularInline):
    model = DetalleCajaPedido
    extra = 0
    can_delete = False

    readonly_fields = (
        'caja_misteriosa',
        'cantidad',
        'precio_unitario',
        'subtotal'
    )

    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


# Pagos del pedido
class PagoInline(admin.StackedInline):
    model = Pago
    extra = 0
    max_num = 1
    can_delete = False

    readonly_fields = (
        'metodo_pago',
        'estado',
        'monto',
        'referencia',
        'fecha_registro'
    )

    fields = readonly_fields

    def has_add_permission(self, request, obj=None):
        return False


# Administración de pedidos
@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'usuario',
        'fecha_pedido',
        'total',
        'estado',
        'metodo_pago',
        'estado_pago'
    )

    list_filter = (
        'estado',
        'fecha_pedido',
        'pago__metodo_pago',
        'pago__estado'
    )

    search_fields = (
        '=id',
        'usuario__username'
    )

    readonly_fields = (
        'usuario',
        'fecha_pedido',
        'total'
    )

    inlines = [
        DetallePedidoInline,
        DetalleCajaPedidoInline,
        PagoInline
    ]

    list_select_related = ('usuario',)

    def metodo_pago(self, obj):
        try:
            return obj.pago.get_metodo_pago_display()
        except Pago.DoesNotExist:
            return 'Sin registro'

    metodo_pago.short_description = 'Método de pago'

    def estado_pago(self, obj):
        try:
            return obj.pago.get_estado_display()
        except Pago.DoesNotExist:
            return 'Sin registro'

    estado_pago.short_description = 'Estado del pago'

    def has_add_permission(self, request):
        return False


# Administración de pagos
@admin.register(Pago)
class PagoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'pedido',
        'cliente',
        'metodo_pago',
        'estado',
        'monto',
        'fecha_registro'
    )

    list_filter = (
        'metodo_pago',
        'estado',
        'fecha_registro'
    )

    search_fields = (
        '=pedido__id',
        'pedido__usuario__username',
        '=referencia'
    )

    readonly_fields = (
        'pedido',
        'metodo_pago',
        'monto',
        'referencia',
        'fecha_registro'
    )

    list_select_related = ('pedido__usuario',)

    def cliente(self, obj):
        return obj.pedido.usuario.username

    cliente.short_description = 'Cliente'

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# Discos sorpresa asignados
@admin.register(DiscoSorpresa)
class DiscoSorpresaAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'pedido',
        'numero_caja',
        'producto'
    )

    search_fields = (
        '=detalle_caja__pedido__id',
        'producto__nombre'
    )

    readonly_fields = (
        'detalle_caja',
        'numero_caja',
        'producto'
    )

    def pedido(self, obj):
        return obj.detalle_caja.pedido

    pedido.short_description = 'Pedido'

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# Administración de envíos
@admin.register(Envio)
class EnvioAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'pedido',
        'estado',
        'paqueteria',
        'numero_seguimiento',
        'fecha_envio'
    )

    list_filter = ('estado',)

    search_fields = (
        '=pedido__id',
        'numero_seguimiento'
    )
