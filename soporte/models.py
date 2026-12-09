from django.db import models
from django.conf import settings


class SolicitudSoporte(models.Model):

    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('en_proceso', 'En proceso'),
        ('resuelta', 'Resuelta'),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    asunto = models.CharField(
        max_length=150
    )

    descripcion = models.TextField()

    fecha_creacion = models.DateTimeField(
        auto_now_add=True
    )

    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente'
    )

    respuesta = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"Solicitud #{self.id} - {self.asunto}"
