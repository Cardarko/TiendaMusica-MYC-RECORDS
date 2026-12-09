from django.urls import path
from . import views

urlpatterns = [
    # Agregar disco
    path(
        'agregar/<int:producto_id>/',
        views.agregar_carrito,
        name='agregar_carrito'
    ),

    # Agregar caja misteriosa
    path(
        'agregar-caja/<int:caja_id>/',
        views.agregar_caja_carrito,
        name='agregar_caja_carrito'
    ),

    # Ver carrito
    path(
        '',
        views.ver_carrito,
        name='ver_carrito'
    ),

    # Aumentar cantidad
    path(
        'aumentar/<int:detalle_id>/',
        views.aumentar_cantidad,
        name='aumentar_cantidad'
    ),

    # Disminuir cantidad
    path(
        'disminuir/<int:detalle_id>/',
        views.disminuir_cantidad,
        name='disminuir_cantidad'
    ),

    # Eliminar artículo
    path(
        'eliminar/<int:detalle_id>/',
        views.eliminar_carrito,
        name='eliminar_carrito'
    ),
]
