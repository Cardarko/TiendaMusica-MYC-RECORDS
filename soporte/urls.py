from django.urls import path
from . import views

urlpatterns = [

    # Crear solicitud
    path(
        'crear/',
        views.crear_solicitud,
        name='crear_solicitud'
    ),

    # Mis solicitudes
    path(
        'mis-solicitudes/',
        views.mis_solicitudes,
        name='mis_solicitudes'
    ),

    # Panel de Soporte Técnico
    path(
        'panel/',
        views.panel_soporte,
        name='panel_soporte'
    ),

    # Atender solicitud
    path(
        'atender/<int:solicitud_id>/',
        views.atender_solicitud,
        name='atender_solicitud'
    ),

]
