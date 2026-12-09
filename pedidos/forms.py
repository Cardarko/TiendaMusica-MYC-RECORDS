import re
from datetime import date

from django import forms
from .models import Envio


# Dirección de envío
class DireccionEnvioForm(forms.Form):

    direccion_entrega = forms.CharField(
        label='Dirección de entrega',
        max_length=500,
        widget=forms.Textarea(
            attrs={
                'placeholder': 'Calle, número, colonia, ciudad, estado y código postal',
                'rows': 3
            }
        )
    )


# Formulario de compra
class CheckoutForm(DireccionEnvioForm):

    metodo_pago = forms.ChoiceField(
        choices=[
            ('tarjeta', 'Tarjeta de crédito o débito')
        ],
        initial='tarjeta',
        widget=forms.HiddenInput()
    )

    titular = forms.CharField(
        label='Nombre del titular',
        min_length=2,
        max_length=60,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Nombre completo',
                'maxlength': '60',
                'autocomplete': 'off'
            }
        )
    )

    numero_tarjeta = forms.CharField(
        label='Número de tarjeta',
        max_length=19,
        widget=forms.TextInput(
            attrs={
                'placeholder': '0000 0000 0000 0000',
                'maxlength': '19',
                'inputmode': 'numeric',
                'autocomplete': 'off'
            }
        )
    )

    vencimiento = forms.CharField(
        label='Fecha de vencimiento',
        max_length=5,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'MM/AA',
                'maxlength': '5',
                'inputmode': 'numeric',
                'autocomplete': 'off'
            }
        )
    )

    cvv = forms.CharField(
        label='Código de seguridad',
        max_length=3,
        widget=forms.PasswordInput(
            attrs={
                'placeholder': 'CVV',
                'maxlength': '3',
                'inputmode': 'numeric',
                'autocomplete': 'off'
            }
        )
    )

    # Validar nombre
    def clean_titular(self):

        titular = self.cleaned_data['titular'].strip()

        patron = r"[^\W\d_]+(?:[ '\-][^\W\d_]+)*"

        if not re.fullmatch(patron, titular, re.UNICODE):
            raise forms.ValidationError(
                'El nombre solamente puede contener letras.'
            )

        return titular

    # Validar número de tarjeta
    def clean_numero_tarjeta(self):

        numero = self.cleaned_data[
            'numero_tarjeta'
        ].replace(' ', '')

        if not re.fullmatch(r'[0-9]{16}', numero):
            raise forms.ValidationError(
                'El número de tarjeta debe contener '
                'exactamente 16 dígitos.'
            )

        return numero

    # Validar fecha
    def clean_vencimiento(self):

        vencimiento = self.cleaned_data['vencimiento']

        if not re.fullmatch(
            r'[0-9]{2}/[0-9]{2}',
            vencimiento
        ):
            raise forms.ValidationError(
                'Utiliza el formato MM/AA.'
            )

        mes, anio = vencimiento.split('/')

        mes = int(mes)
        anio = 2000 + int(anio)

        if mes < 1 or mes > 12:
            raise forms.ValidationError(
                'Introduce un mes válido.'
            )

        hoy = date.today()

        if (anio, mes) < (hoy.year, hoy.month):
            raise forms.ValidationError(
                'La tarjeta está vencida.'
            )

        return vencimiento

    # Validar CVV
    def clean_cvv(self):

        cvv = self.cleaned_data['cvv']

        if not re.fullmatch(r'[0-9]{3}', cvv):
            raise forms.ValidationError(
                'El código de seguridad debe '
                'contener exactamente 3 dígitos.'
            )

        return cvv

    # No conservar datos bancarios
    def clean(self):

        datos = super().clean()

        if not self.errors:
            datos['numero_tarjeta'] = ''
            datos['vencimiento'] = ''
            datos['cvv'] = ''

        return datos

# Formulario de envíos
class GestionEnvioForm(forms.ModelForm):

    class Meta:
        model = Envio

        fields = [
            'estado',
            'paqueteria',
            'numero_seguimiento'
        ]

        labels = {
            'estado': 'Estado del envío',
            'paqueteria': 'Paquetería',
            'numero_seguimiento': 'Número de seguimiento'
        }

        widgets = {
            'paqueteria': forms.TextInput(attrs={
                'placeholder': ''
            }),
            'numero_seguimiento': forms.TextInput(attrs={
                'placeholder': 'Número de guía'
            })
        }

    def clean(self):
        datos = super().clean()

        estado = datos.get('estado')
        paqueteria = (datos.get('paqueteria') or '').strip()
        seguimiento = (datos.get('numero_seguimiento') or '').strip()

        if estado in ['enviado', 'entregado']:

            if not paqueteria:
                self.add_error(
                    'paqueteria',
                    'Debes indicar la paquetería.'
                )

            if not seguimiento:
                self.add_error(
                    'numero_seguimiento',
                    'Debes indicar el número de seguimiento.'
                )

        return datos
