from django.contrib import admin
from .models import SolicitudSoporte


@admin.register(SolicitudSoporte)
class SolicitudSoporteAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'usuario',
        'asunto',
        'estado',
        'fecha_creacion'
    )

    list_filter = (
        'estado',
        'fecha_creacion'
    )

    search_fields = (
        'usuario__username',
        'asunto'
    )

    readonly_fields = (
        'usuario',
        'asunto',
        'descripcion',
        'fecha_creacion'
    )

    fields = (
        'usuario',
        'asunto',
        'descripcion',
        'fecha_creacion',
        'estado',
        'respuesta'
    )

    def has_add_permission(self, request):
        return False
