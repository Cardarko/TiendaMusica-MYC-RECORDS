from decimal import Decimal

from django.core.validators import (
    MinValueValidator,
    MaxValueValidator
)
from django.db import models
from django.utils import timezone


# Productos musicales
class Producto(models.Model):

    nombre = models.CharField(max_length=150)
    artista = models.CharField(max_length=120)
    genero = models.CharField(max_length=50)
    descripcion = models.TextField(blank=True)

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    cantidad = models.PositiveIntegerField(
        default=0
    )

    estado = models.CharField(
        max_length=50
    )

    # Producto destacado
    destacado = models.BooleanField(
        default=False
    )

    imagen = models.ImageField(
        upload_to='productos/',
        blank=True,
        null=True
    )

    # Actualizar inventario
    def actualizar_stock(self, cantidad_vendida):

        if cantidad_vendida <= 0:
            raise ValueError(
                "La cantidad debe ser mayor a cero"
            )

        if cantidad_vendida > self.cantidad:
            raise ValueError(
                "No hay suficientes productos"
            )

        self.cantidad -= cantidad_vendida

        self.save(
            update_fields=['cantidad']
        )

    # Consultar descuento
    def descuento_activo(self):

        try:
            promocion = self.promocion

        except Promocion.DoesNotExist:
            return None

        if promocion.esta_vigente():
            return promocion.descuento

        return None

    # Calcular precio final
    def precio_final(self):

        descuento = self.descuento_activo()

        if descuento is None:
            return self.precio

        precio = self.precio * (
            Decimal('1')
            - descuento / Decimal('100')
        )

        return precio.quantize(
            Decimal('0.01')
        )

    def __str__(self):
        return self.nombre


# Promociones
class Promocion(models.Model):

    nombre = models.CharField(
        max_length=150
    )

    producto = models.OneToOneField(
        Producto,
        on_delete=models.CASCADE,
        related_name='promocion'
    )

    descuento = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(
                Decimal('0.01')
            ),
            MaxValueValidator(
                Decimal('100.00')
            )
        ]
    )

    fecha_inicio = models.DateField()
    fecha_fin = models.DateField()

    activa = models.BooleanField(
        default=True
    )

    # Verificar vigencia
    def esta_vigente(self):

        hoy = timezone.localdate()

        return (
            self.activa
            and self.fecha_inicio <= hoy <= self.fecha_fin
        )

    def __str__(self):
        return self.nombre


# Cajas misteriosas
class CajaMisteriosa(models.Model):

    # Modalidades de caja
    TIPOS = [
        ('genero', 'Por género musical'),
        ('aleatoria', 'Aleatoria'),
    ]

    nombre = models.CharField(
        max_length=150
    )

    tipo = models.CharField(
        max_length=20,
        choices=TIPOS,
        default='genero'
    )

    genero = models.CharField(
        max_length=50,
        blank=True
    )

    descripcion = models.TextField(
        blank=True
    )

    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    cantidad = models.PositiveIntegerField(
        default=0
    )

    cantidad_discos = models.PositiveIntegerField(
        default=1,
        validators=[
            MinValueValidator(1)
        ]
    )

    imagen = models.ImageField(
        upload_to='cajas_misteriosas/',
        blank=True,
        null=True
    )

    # Discos posibles para cada caja
    productos_posibles = models.ManyToManyField(
        Producto,
        related_name='cajas_misteriosas',
        blank=True
    )

    activa = models.BooleanField(
        default=True
    )

    def __str__(self):
        return self.nombre


# Publicaciones para redes sociales
class PublicacionMarketing(models.Model):

    REDES_SOCIALES = [
        ('instagram', 'Instagram'),
        ('facebook', 'Facebook'),
        ('tiktok', 'TikTok'),
        ('otra', 'Otra'),
    ]

    ESTADOS = [
        ('borrador', 'Borrador'),
        ('lista', 'Lista para publicar'),
        ('publicada', 'Publicada'),
    ]

    titulo = models.CharField(
        max_length=150
    )

    descripcion = models.TextField()

    red_social = models.CharField(
        max_length=20,
        choices=REDES_SOCIALES,
        default='instagram'
    )

    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='publicaciones_marketing'
    )

    imagen = models.ImageField(
        upload_to='publicaciones_marketing/',
        blank=True,
        null=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='borrador'
    )

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    fecha_actualizacion = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ['-fecha_creacion']
        verbose_name = 'Publicación de Marketing'
        verbose_name_plural = 'Publicaciones de Marketing'

    def __str__(self):
        return self.titulo
