from django.urls import path
from . import views

urlpatterns = [

    path(
        '',
        views.lista_productos,
        name='lista_productos'
    ),

    path(
        'panel/',
        views.panel_administracion,
        name='panel_administracion'
    ),

    path(
        'panel/agregar/',
        views.crear_producto,
        name='crear_producto'
    ),

    path(
        'panel/editar/<int:producto_id>/',
        views.editar_producto,
        name='editar_producto'
    ),

    path(
        'panel/eliminar/<int:producto_id>/',
        views.eliminar_producto,
        name='eliminar_producto'
    ),

    path(
        'panel/discos/estado/<int:producto_id>/',
        views.cambiar_estado_producto,
        name='cambiar_estado_producto'
    ),

    path(
        'panel/cajas/agregar/',
        views.crear_caja,
        name='crear_caja'
    ),

    path(
        'panel/cajas/editar/<int:caja_id>/',
        views.editar_caja,
        name='editar_caja'
    ),

    path(
        'panel/cajas/estado/<int:caja_id>/',
        views.cambiar_estado_caja,
        name='cambiar_estado_caja'
    ),

    path(
        'marketing/',
        views.panel_marketing,
        name='panel_marketing'
    ),

    path(
        'marketing/crear/',
        views.crear_promocion,
        name='crear_promocion'
    ),

    path(
        'marketing/editar/<int:promocion_id>/',
        views.editar_promocion,
        name='editar_promocion'
    ),

    path(
        'marketing/estado/<int:promocion_id>/',
        views.cambiar_estado_promocion,
        name='cambiar_estado_promocion'
    ),

    path(
        'marketing/destacado/<int:producto_id>/',
        views.cambiar_destacado,
        name='cambiar_destacado'
    ),

    path(
        'marketing/publicaciones/crear/',
        views.crear_publicacion,
        name='crear_publicacion'
    ),

    path(
        'marketing/publicaciones/editar/<int:publicacion_id>/',
        views.editar_publicacion,
        name='editar_publicacion'
    ),

    path(
        'marketing/publicaciones/eliminar/<int:publicacion_id>/',
        views.eliminar_publicacion,
        name='eliminar_publicacion'
    ),

]
