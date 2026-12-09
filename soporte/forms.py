from django import forms
from .models import SolicitudSoporte


class SolicitudSoporteForm(forms.ModelForm):

    class Meta:
        model = SolicitudSoporte

        fields = [
            'asunto',
            'descripcion'
        ]

        widgets = {
            'asunto': forms.TextInput(
                attrs={
                    'placeholder': 'Escribe el asunto'
                }
            ),

            'descripcion': forms.Textarea(
                attrs={
                    'placeholder': 'Describe tu problema',
                    'rows': 5
                }
            ),
        }
