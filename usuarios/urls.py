from django.urls import path
from . import views

urlpatterns = [
    path(
        'registro/',
        views.registro,
        name='registro'
    ),

    path(
        'gestion/',
        views.gestionar_usuarios,
        name='gestionar_usuarios'
    ),

    path(
        'gestion/editar/<int:usuario_id>/',
        views.editar_rol,
        name='editar_rol'
    ),
]
