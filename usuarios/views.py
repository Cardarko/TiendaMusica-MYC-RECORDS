from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy

from .forms import RolUsuarioForm


# Inicio de sesión por roles
class LoginPorRolView(LoginView):

    template_name = 'registration/login.html'

    def get_default_redirect_url(self):

        usuario = self.request.user

        if usuario.is_superuser or usuario.groups.filter(
            name='Administrador'
        ).exists():
            return reverse_lazy('panel_administracion')

        if usuario.groups.filter(
            name='Marketing'
        ).exists():
            return reverse_lazy('panel_marketing')

        if usuario.groups.filter(
            name__in=['Soporte', 'Soporte Técnico']
        ).exists():
            return reverse_lazy('panel_soporte')

        return reverse_lazy('lista_productos')


# Registro de clientes
def registro(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            with transaction.atomic():

                usuario = form.save()

                grupo_cliente, creado = Group.objects.get_or_create(
                    name='Cliente'
                )

                usuario.groups.add(grupo_cliente)

            login(request, usuario)

            return redirect('lista_productos')

    else:

        form = UserCreationForm()

    return render(
        request,
        'registration/registro.html',
        {
            'form': form
        }
    )


# Gestión de usuarios
@login_required
def gestionar_usuarios(request):

    administrador = request.user

    tiene_permiso = (
        administrador.is_superuser
        or (
            administrador.is_staff
            and administrador.groups.filter(
                name='Administrador'
            ).exists()
        )
    )

    if not tiene_permiso:
        raise PermissionDenied(
            'No tienes permiso para gestionar usuarios.'
        )

    Usuario = get_user_model()

    usuarios = Usuario.objects.prefetch_related(
        'groups'
    ).order_by('username')

    return render(
        request,
        'usuarios/gestionar_usuarios.html',
        {
            'usuarios': usuarios
        }
    )


# Editar rol de usuario
@login_required
def editar_rol(request, usuario_id):

    administrador = request.user

    tiene_permiso = (
        administrador.is_superuser
        or (
            administrador.is_staff
            and administrador.groups.filter(
                name='Administrador'
            ).exists()
        )
    )

    if not tiene_permiso:
        raise PermissionDenied(
            'No tienes permiso para modificar roles.'
        )

    usuario = get_object_or_404(
        get_user_model(),
        id=usuario_id
    )

    if usuario.is_superuser or usuario == administrador:

        messages.error(
            request,
            'No puedes modificar el rol de esta cuenta.'
        )

        return redirect('gestionar_usuarios')

    if request.method == 'POST':

        formulario = RolUsuarioForm(request.POST)

        if formulario.is_valid():

            rol = formulario.cleaned_data['rol']

            with transaction.atomic():

                grupo, creado = Group.objects.get_or_create(
                    name=rol
                )

                usuario.groups.set([grupo])

                usuario.is_staff = rol == 'Administrador'

                usuario.save(
                    update_fields=['is_staff']
                )

            messages.success(
                request,
                'El rol del usuario se actualizó correctamente.'
            )

            return redirect('gestionar_usuarios')

    else:

        rol_actual = usuario.groups.filter(
            name__in=[
                'Cliente',
                'Administrador',
                'Marketing',
                'Soporte Técnico',
                'Soporte'
            ]
        ).values_list(
            'name',
            flat=True
        ).first()

        formulario = RolUsuarioForm(
            initial={
                'rol': 'Soporte Técnico' if rol_actual == 'Soporte' else rol_actual or 'Cliente'
            }
        )

    return render(
        request,
        'usuarios/editar_rol.html',
        {
            'formulario': formulario,
            'cuenta': usuario
        }
    )
