import uuid

from django.db import models
from django.conf import settings
from productos.models import Producto, CajaMisteriosa


# Modelo principal del pedido
class Pedido(models.Model):

    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    fecha_pedido = models.DateTimeField(
        auto_now_add=True
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )

    def __str__(self):
        return f"Pedido #{self.id} - {self.usuario.username}"


# Discos comprados
class DetallePedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )

    cantidad = models.PositiveIntegerField()

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return f"{self.producto.nombre} - {self.cantidad}"


# Cajas misteriosas compradas
class DetalleCajaPedido(models.Model):

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='cajas_compradas'
    )

    caja_misteriosa = models.ForeignKey(
        CajaMisteriosa,
        on_delete=models.PROTECT
    )

    cantidad = models.PositiveIntegerField()

    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return (
            f"{self.caja_misteriosa.nombre} "
            f"- {self.cantidad}"
        )


# Discos asignados a las cajas
class DiscoSorpresa(models.Model):

    detalle_caja = models.ForeignKey(
        DetalleCajaPedido,
        on_delete=models.CASCADE,
        related_name='discos_sorpresa'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT
    )

    numero_caja = models.PositiveIntegerField()

    def __str__(self):
        return (
            f"Caja {self.numero_caja} - "
            f"{self.producto.nombre}"
        )


# Datos de envío
class Envio(models.Model):

    ESTADOS_ENVIO = [
        ('pendiente', 'Pendiente'),
        ('preparacion', 'En preparación'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
    ]

    pedido = models.OneToOneField(
        Pedido,
        on_delete=models.CASCADE,
        related_name='envio'
    )

    direccion_entrega = models.TextField()

    paqueteria = models.CharField(
        max_length=100,
        blank=True
    )

    numero_seguimiento = models.CharField(
        max_length=100,
        blank=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS_ENVIO,
        default='pendiente'
    )

    fecha_envio = models.DateTimeField(
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Envío del pedido #{self.pedido.id}"


# Información del pago
class Pago(models.Model):

    METODOS_PAGO = [
        ('tarjeta', 'Tarjeta de crédito o débito'),
        ('transferencia', 'Transferencia bancaria'),
        ('contra_entrega', 'Pago contra entrega'),
    ]

    ESTADOS_PAGO = [
        ('pendiente', 'Pendiente'),
        ('aprobado_prueba', 'Aprobado (prueba)'),
        ('rechazado_prueba', 'Rechazado (prueba)'),
        ('cancelado', 'Cancelado'),
    ]

    pedido = models.OneToOneField(
        Pedido,
        on_delete=models.PROTECT,
        related_name='pago'
    )

    metodo_pago = models.CharField(
        max_length=20,
        choices=METODOS_PAGO
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS_PAGO,
        default='pendiente'
    )

    monto = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    referencia = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False
    )

    fecha_registro = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return (
            f"Pago del pedido #{self.pedido.id} "
            f"- {self.get_metodo_pago_display()}"
        )
