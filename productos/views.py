from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models.deletion import ProtectedError
from django.urls import reverse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import (
    ProductoForm,
    CajaMisteriosaForm,
    PromocionForm,
    PublicacionMarketingForm
)

from .models import (
    Producto,
    CajaMisteriosa,
    Promocion,
    PublicacionMarketing
)


# Catálogo
def lista_productos(request):

    productos = Producto.objects.select_related(
        'promocion'
    ).exclude(
        estado__iexact='Oculto'
    ).order_by('nombre')

    destacados = productos.filter(
        destacado=True
    )

    cajas = CajaMisteriosa.objects.filter(
        activa=True,
        cantidad__gt=0
    ).order_by('nombre')

    return render(
        request,
        'productos/lista.html',
        {
            'productos': productos,
            'destacados': destacados,
            'cajas': cajas
        }
    )


# Panel de administración
@staff_member_required
def panel_administracion(request):

    verificar_administrador(request.user)

    todos = Producto.objects.all().order_by('nombre', 'id')

    ocultos = todos.filter(
        estado__iexact='Oculto'
    )

    visibles = todos.exclude(
        estado__iexact='Oculto'
    )

    filtro_discos = request.GET.get('discos', 'visibles')

    if filtro_discos == 'ocultos':
        productos = ocultos

    elif filtro_discos == 'todos':
        productos = todos

    else:
        filtro_discos = 'visibles'
        productos = visibles

    total_productos = productos.count()

    ver_todos = request.GET.get('inventario') == 'todos'

    if not ver_todos:
        productos = productos[:5]

    cajas = CajaMisteriosa.objects.all().order_by('nombre')

    total_activas = cajas.filter(activa=True).count()
    total_inactivas = cajas.filter(activa=False).count()

    filtro_cajas = request.GET.get('cajas', 'activas')

    if filtro_cajas == 'inactivas':

        cajas = cajas.filter(activa=False)

    elif filtro_cajas != 'todas':

        filtro_cajas = 'activas'
        cajas = cajas.filter(activa=True)

    return render(
        request,
        'productos/panel_admin.html',
        {
            'productos': productos,
            'cajas': cajas,
            'total_productos': total_productos,
            'total_visibles': visibles.count(),
            'total_ocultos': ocultos.count(),
            'ver_todos': ver_todos,
            'filtro_discos': filtro_discos,
            'filtro_cajas': filtro_cajas,
            'total_activas': total_activas,
            'total_inactivas': total_inactivas
        }
    )


# Permisos del administrador
def verificar_administrador(usuario):

    if usuario.is_superuser:
        return

    if not usuario.groups.filter(
        name='Administrador'
    ).exists():

        raise PermissionDenied(
            'No tienes permiso para administrar productos.'
        )


# Agregar disco
@login_required
def crear_producto(request):

    verificar_administrador(request.user)

    if request.method == 'POST':

        formulario = ProductoForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'El disco se agregó correctamente.'
            )

            return redirect('panel_administracion')

    else:

        formulario = ProductoForm()

    return render(
        request,
        'productos/formulario_producto.html',
        {
            'formulario': formulario,
            'titulo': 'Agregar disco',
            'texto_boton': 'Guardar disco'
        }
    )


# Editar disco
@login_required
def editar_producto(request, producto_id):

    verificar_administrador(request.user)

    producto = get_object_or_404(
        Producto,
        id=producto_id
    )

    if request.method == 'POST':

        formulario = ProductoForm(
            request.POST,
            request.FILES,
            instance=producto
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'El disco se actualizó correctamente.'
            )

            return redirect('panel_administracion')

    else:

        formulario = ProductoForm(
            instance=producto
        )

    return render(
        request,
        'productos/formulario_producto.html',
        {
            'formulario': formulario,
            'titulo': 'Editar disco',
            'texto_boton': 'Guardar cambios'
        }
    )


# Agregar caja misteriosa
@login_required
def crear_caja(request):

    verificar_administrador(request.user)

    if request.method == 'POST':

        formulario = CajaMisteriosaForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La caja misteriosa se agregó correctamente.'
            )

            return redirect('panel_administracion')

    else:

        formulario = CajaMisteriosaForm()

    return render(
        request,
        'productos/formulario_producto.html',
        {
            'formulario': formulario,
            'titulo': 'Agregar caja misteriosa',
            'texto_boton': 'Guardar caja'
        }
    )


# Editar caja misteriosa
@login_required
def editar_caja(request, caja_id):

    verificar_administrador(request.user)

    caja = get_object_or_404(
        CajaMisteriosa,
        id=caja_id
    )

    if request.method == 'POST':

        formulario = CajaMisteriosaForm(
            request.POST,
            request.FILES,
            instance=caja
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La caja misteriosa se actualizó correctamente.'
            )

            return redirect('panel_administracion')

    else:

        formulario = CajaMisteriosaForm(
            instance=caja
        )

    return render(
        request,
        'productos/formulario_producto.html',
        {
            'formulario': formulario,
            'titulo': 'Editar caja misteriosa',
            'texto_boton': 'Guardar cambios'
        }
    )


# Permisos de Marketing
def verificar_marketing(usuario):

    if usuario.is_superuser:
        return

    tiene_permiso = usuario.groups.filter(
        name__in=[
            'Marketing',
            'Administrador'
        ]
    ).exists()

    if not tiene_permiso:

        raise PermissionDenied(
            'No tienes permiso para administrar Marketing.'
        )


# Panel de Marketing
@login_required
def panel_marketing(request):

    verificar_marketing(request.user)

    promociones = Promocion.objects.select_related(
        'producto'
    ).order_by('-fecha_inicio')

    productos = Producto.objects.all().order_by('nombre')

    publicaciones = PublicacionMarketing.objects.select_related(
        'producto'
    ).all()

    total_promociones = promociones.count()

    promociones_activas = sum(
        1
        for promocion in promociones
        if promocion.esta_vigente()
    )

    total_destacados = productos.filter(
        destacado=True
    ).count()

    total_publicaciones = publicaciones.count()

    total_productos = productos.count()

    ver_todos_destacados = (
        request.GET.get('destacados') == 'todos'
    )

    if not ver_todos_destacados:

        productos = productos[:5]

    return render(
        request,
        'productos/panel_marketing.html',
        {
            'promociones': promociones,
            'productos': productos,
            'publicaciones': publicaciones,
            'total_promociones': total_promociones,
            'promociones_activas': promociones_activas,
            'total_destacados': total_destacados,
            'total_publicaciones': total_publicaciones,
            'total_productos': total_productos,
            'ver_todos_destacados': ver_todos_destacados
        }
    )


# Crear promoción
@login_required
def crear_promocion(request):

    verificar_marketing(request.user)

    if request.method == 'POST':

        formulario = PromocionForm(request.POST)

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La promoción se creó correctamente.'
            )

            return redirect('panel_marketing')

    else:

        formulario = PromocionForm()

    return render(
        request,
        'productos/formulario_promocion.html',
        {
            'formulario': formulario,
            'titulo': 'Crear promoción',
            'texto_boton': 'Guardar promoción'
        }
    )


# Editar promoción
@login_required
def editar_promocion(request, promocion_id):

    verificar_marketing(request.user)

    promocion = get_object_or_404(
        Promocion,
        id=promocion_id
    )

    if request.method == 'POST':

        formulario = PromocionForm(
            request.POST,
            instance=promocion
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La promoción se actualizó correctamente.'
            )

            return redirect('panel_marketing')

    else:

        formulario = PromocionForm(
            instance=promocion
        )

    return render(
        request,
        'productos/formulario_promocion.html',
        {
            'formulario': formulario,
            'titulo': 'Editar promoción',
            'texto_boton': 'Guardar cambios'
        }
    )


# Activar o desactivar promoción
@login_required
@require_POST
def cambiar_estado_promocion(request, promocion_id):

    verificar_marketing(request.user)

    promocion = get_object_or_404(
        Promocion,
        id=promocion_id
    )

    promocion.activa = not promocion.activa

    promocion.save(
        update_fields=['activa']
    )

    if promocion.activa:

        messages.success(
            request,
            'La promoción se habilitó correctamente.'
        )

    else:

        messages.success(
            request,
            'La promoción se desactivó correctamente.'
        )

    return redirect('panel_marketing')


# Destacar o quitar destacado
@login_required
@require_POST
def cambiar_destacado(request, producto_id):

    verificar_marketing(request.user)

    producto = get_object_or_404(
        Producto,
        id=producto_id
    )

    producto.destacado = not producto.destacado

    producto.save(
        update_fields=['destacado']
    )

    if producto.destacado:

        messages.success(
            request,
            f'{producto.nombre} ahora es un producto destacado.'
        )

    else:

        messages.success(
            request,
            f'{producto.nombre} dejó de ser un producto destacado.'
        )

    url = reverse('panel_marketing')

    if request.POST.get('destacados') == 'todos':

        url += '?destacados=todos'

    return redirect(url + '#destacados')


# Crear publicación
@login_required
def crear_publicacion(request):

    verificar_marketing(request.user)

    if request.method == 'POST':

        formulario = PublicacionMarketingForm(
            request.POST,
            request.FILES
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La publicación se creó correctamente.'
            )

            return redirect('panel_marketing')

    else:

        formulario = PublicacionMarketingForm()

    return render(
        request,
        'productos/formulario_publicacion.html',
        {
            'formulario': formulario,
            'titulo': 'Crear publicación',
            'texto_boton': 'Guardar publicación'
        }
    )


# Editar publicación
@login_required
def editar_publicacion(request, publicacion_id):

    verificar_marketing(request.user)

    publicacion = get_object_or_404(
        PublicacionMarketing,
        id=publicacion_id
    )

    if request.method == 'POST':

        formulario = PublicacionMarketingForm(
            request.POST,
            request.FILES,
            instance=publicacion
        )

        if formulario.is_valid():

            formulario.save()

            messages.success(
                request,
                'La publicación se actualizó correctamente.'
            )

            return redirect('panel_marketing')

    else:

        formulario = PublicacionMarketingForm(
            instance=publicacion
        )

    return render(
        request,
        'productos/formulario_publicacion.html',
        {
            'formulario': formulario,
            'titulo': 'Editar publicación',
            'texto_boton': 'Guardar cambios'
        }
    )


# Eliminar publicación
@login_required
@require_POST
def eliminar_publicacion(request, publicacion_id):

    verificar_marketing(request.user)

    publicacion = get_object_or_404(
        PublicacionMarketing,
        id=publicacion_id
    )

    publicacion.delete()

    messages.success(
        request,
        'La publicación se eliminó correctamente.'
    )

    return redirect('panel_marketing')


# Regresar al inventario
def regresar_inventario(request, seccion):

    discos = request.POST.get('discos', 'visibles')
    cajas = request.POST.get('cajas', 'activas')
    inventario = request.POST.get('inventario', '')

    if discos not in ('visibles', 'ocultos', 'todos'):

        discos = 'visibles'

    if cajas not in ('activas', 'inactivas', 'todas'):

        cajas = 'activas'

    url = reverse('panel_administracion')

    url += f'?discos={discos}&cajas={cajas}'

    if inventario == 'todos':

        url += '&inventario=todos'

    return redirect(url + '#' + seccion)


# Ocultar o mostrar disco
@login_required
@require_POST
def cambiar_estado_producto(request, producto_id):

    verificar_administrador(request.user)

    producto = get_object_or_404(
        Producto,
        id=producto_id
    )

    accion = request.POST.get('visible')

    if accion not in ('0', '1'):

        messages.error(
            request,
            'Estado no válido.'
        )

        return regresar_inventario(
            request,
            'inventario'
        )

    producto.estado = (
        'Disponible' if accion == '1' else 'Oculto'
    )

    producto.save(
        update_fields=['estado']
    )

    if accion == '1':

        messages.success(
            request,
            'El disco se mostró correctamente.'
        )

    else:

        messages.success(
            request,
            'El disco se ocultó correctamente.'
        )

    return regresar_inventario(
        request,
        'inventario'
    )


# Eliminar disco
@login_required
@require_POST
def eliminar_producto(request, producto_id):

    verificar_administrador(request.user)

    producto = get_object_or_404(
        Producto,
        id=producto_id
    )

    if producto.cajas_misteriosas.exists():

        messages.error(
            request,
            'No puedes eliminar este disco porque pertenece '
            'a una caja misteriosa. Puedes ocultarlo.'
        )

        return regresar_inventario(
            request,
            'inventario'
        )

    try:

        producto.delete()

        messages.success(
            request,
            'El disco se eliminó correctamente.'
        )

    except ProtectedError:

        messages.error(
            request,
            'No puedes eliminar este disco porque forma parte '
            'del historial de compras. Puedes ocultarlo.'
        )

    return regresar_inventario(
        request,
        'inventario'
    )


# Ocultar o mostrar caja
@login_required
@require_POST
def cambiar_estado_caja(request, caja_id):

    verificar_administrador(request.user)

    caja = get_object_or_404(
        CajaMisteriosa,
        id=caja_id
    )

    estado = request.POST.get('activa')

    if estado not in ('0', '1'):

        messages.error(
            request,
            'Estado no válido.'
        )

        return regresar_inventario(
            request,
            'cajas'
        )

    if estado == '1':

        productos = caja.productos_posibles.exclude(
            estado__iexact='Oculto'
        ).filter(
            cantidad__gt=0
        )

        if caja.tipo == 'genero':

            genero = caja.genero.strip().casefold()

            if not genero or any(
                p.genero.strip().casefold() != genero
                for p in caja.productos_posibles.all()
            ):

                messages.error(
                    request,
                    'Revisa el género de los discos '
                    'antes de mostrar la caja.'
                )

                return regresar_inventario(
                    request,
                    'cajas'
                )

        elif caja.tipo != 'aleatoria':

            messages.error(
                request,
                'Tipo de caja no válido.'
            )

            return regresar_inventario(
                request,
                'cajas'
            )

        if (
            caja.cantidad_discos < 1
            or productos.count() < caja.cantidad_discos
        ):

            messages.error(
                request,
                'La caja necesita suficientes discos '
                'visibles y con existencias.'
            )

            return regresar_inventario(
                request,
                'cajas'
            )

    caja.activa = estado == '1'

    caja.save(
        update_fields=['activa']
    )

    if caja.activa:

        messages.success(
            request,
            'La caja se mostró correctamente.'
        )

    else:

        messages.success(
            request,
            'La caja se ocultó correctamente.'
        )

    return regresar_inventario(
        request,
        'cajas'
    )
