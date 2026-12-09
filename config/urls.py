from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from django.conf import settings
from django.conf.urls.static import static

from usuarios.views import LoginPorRolView


urlpatterns = [

    # Administración
    path(
        'admin/',
        admin.site.urls
    ),

    # Productos
    path(
        'productos/',
        include('productos.urls')
    ),

    # Carrito
    path(
        'carrito/',
        include('carrito.urls')
    ),

    # Inicio de sesión por roles
    path(
        'cuentas/login/',
        LoginPorRolView.as_view(),
        name='login'
    ),

    # Autenticación de Django
    path(
        'cuentas/',
        include('django.contrib.auth.urls')
    ),

    # Usuarios
    path(
        'usuarios/',
        include('usuarios.urls')
    ),

    # Pedidos
    path(
        'pedidos/',
        include('pedidos.urls')
    ),

    # Soporte
    path(
        'soporte/',
        include('soporte.urls')
    ),

    # Reportes
    path(
        'reportes/',
        include('reportes.urls')
    ),

    # Página principal
    path(
        '',
        RedirectView.as_view(
            pattern_name='lista_productos',
            permanent=False
        )
    ),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
