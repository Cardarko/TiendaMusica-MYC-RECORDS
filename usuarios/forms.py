from django import forms


# Asignación de roles
class RolUsuarioForm(forms.Form):

    rol = forms.ChoiceField(
        label='Rol del usuario',
        choices=[
            ('Cliente', 'Cliente'),
            ('Administrador', 'Administrador'),
            ('Marketing', 'Marketing'),
            ('Soporte Técnico', 'Soporte Técnico')
        ],
        widget=forms.Select()
    )
