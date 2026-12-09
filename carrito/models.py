from django.conf import settings
from django.db import models
from django.db.models import Q
from productos.models import Producto, CajaMisteriosa


class Carrito(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Carrito de {self.usuario.username}"


class DetalleCarrito(models.Model):
    carrito = models.ForeignKey(
        Carrito,
        on_delete=models.CASCADE,
        related_name='detalles'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    caja_misteriosa = models.ForeignKey(
        CajaMisteriosa,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['carrito', 'producto'],
                name='producto_unico_por_carrito'
            ),
            models.UniqueConstraint(
                fields=['carrito', 'caja_misteriosa'],
                name='caja_unica_por_carrito'
            ),
            models.CheckConstraint(
                condition=(
                    Q(producto__isnull=False, caja_misteriosa__isnull=True)
                    | Q(producto__isnull=True, caja_misteriosa__isnull=False)
                ),
                name='detalle_carrito_un_solo_tipo'
            )
        ]

    def __str__(self):
        if self.producto:
            return f"{self.producto.nombre} - {self.cantidad}"

        return f"{self.caja_misteriosa.nombre} - {self.cantidad}"

    def precio_unitario(self):
        if self.producto:
            return self.producto.precio_final()

        return self.caja_misteriosa.precio

    def subtotal(self):
        return self.precio_unitario() * self.cantidad
