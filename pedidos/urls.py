from django.urls import path
from . import views

urlpatterns = [

    # Gestión de pedidos
    path(
        'gestion/',
        views.gestionar_pedidos,
        name='gestionar_pedidos'
    ),

    # Gestión de envíos
    path(
        'gestion/envios/',
        views.gestionar_envios,
        name='gestionar_envios'
    ),

    # Editar envío
    path(
        'gestion/envios/editar/<int:envio_id>/',
        views.editar_envio,
        name='editar_envio'
    ),

    # Confirmar pedido
    path(
        'confirmar/',
        views.confirmar_pedido,
        name='confirmar_pedido'
    ),

    # Historial de pedidos
    path(
        'historial/',
        views.historial_pedidos,
        name='historial_pedidos'
    ),

    # Detalle de pedido
    path(
        '<int:pedido_id>/',
        views.detalle_pedido,
        name='detalle_pedido'
    ),

]
