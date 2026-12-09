from django import forms

from .models import (
    Producto,
    Promocion,
    PublicacionMarketing,
    CajaMisteriosa
)


# Formulario de promociones
class PromocionForm(forms.ModelForm):

    class Meta:
        model = Promocion

        fields = [
            'nombre',
            'producto',
            'descuento',
            'fecha_inicio',
            'fecha_fin',
            'activa'
        ]

        labels = {
            'nombre': 'Nombre de la promoción',
            'producto': 'Producto',
            'descuento': 'Descuento (%)',
            'fecha_inicio': 'Fecha de inicio',
            'fecha_fin': 'Fecha de finalización',
            'activa': 'Promoción habilitada'
        }

        widgets = {
            'nombre': forms.TextInput(attrs={
                'placeholder': 'Ej. Descuento de temporada',
                'maxlength': '150'
            }),

            'producto': forms.Select(),

            'descuento': forms.NumberInput(attrs={
                'min': '0.01',
                'max': '100',
                'step': '0.01'
            }),

            'fecha_inicio': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),

            'fecha_fin': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            )
        }

    def clean(self):
        datos = super().clean()

        inicio = datos.get('fecha_inicio')
        fin = datos.get('fecha_fin')

        if inicio and fin and fin < inicio:
            self.add_error(
                'fecha_fin',
                'La fecha de finalización no puede ser anterior al inicio.'
            )

        return datos


# Formulario de publicaciones de Marketing
class PublicacionMarketingForm(forms.ModelForm):

    class Meta:
        model = PublicacionMarketing

        fields = [
            'titulo',
            'descripcion',
            'red_social',
            'producto',
            'imagen',
            'estado'
        ]

        labels = {
            'titulo': 'Título de la publicación',
            'descripcion': 'Contenido publicitario',
            'red_social': 'Red social',
            'producto': 'Álbum relacionado',
            'imagen': 'Imagen de la publicación',
            'estado': 'Estado de la publicación'
        }

        widgets = {
            'titulo': forms.TextInput(
                attrs={
                    'class': 'campo-formulario',
                    'placeholder': 'Ej. Descubre nuestro álbum de la semana',
                    'maxlength': '150'
                }
            ),

            'descripcion': forms.Textarea(
                attrs={
                    'class': 'campo-formulario',
                    'rows': 5,
                    'placeholder': 'Escribe el contenido de la publicación'
                }
            ),

            'red_social': forms.Select(
                attrs={
                    'class': 'campo-formulario'
                }
            ),

            'producto': forms.Select(
                attrs={
                    'class': 'campo-formulario'
                }
            ),

            'imagen': forms.ClearableFileInput(
                attrs={
                    'class': 'campo-formulario',
                    'accept': 'image/*'
                }
            ),

            'estado': forms.Select(
                attrs={
                    'class': 'campo-formulario'
                }
            )
        }

class PrecioValidoMixin:
    def clean_precio(self):
        precio = self.cleaned_data['precio']

        if precio <= 0:
            raise forms.ValidationError(
                'El precio debe ser mayor a cero.'
            )

        return precio


# Formulario de productos
class ProductoForm(PrecioValidoMixin, forms.ModelForm):

    class Meta:
        model = Producto

        fields = [
            'nombre',
            'artista',
            'genero',
            'descripcion',
            'precio',
            'cantidad',
            'estado',
            'destacado',
            'imagen'
        ]

        labels = {
            'nombre': 'Nombre del disco',
            'artista': 'Artista',
            'genero': 'Género musical',
            'descripcion': 'Descripción',
            'precio': 'Precio (MXN)',
            'cantidad': 'Existencias',
            'estado': 'Estado',
            'destacado': 'Producto destacado',
            'imagen': 'Portada del disco'
        }

        widgets = {
            'descripcion': forms.Textarea(attrs={
                'rows': 4
            }),
            'precio': forms.NumberInput(attrs={
                'min': '0.01',
                'step': '0.01'
            }),
            'cantidad': forms.NumberInput(attrs={
                'min': '0'
            }),
            'imagen': forms.ClearableFileInput(attrs={
                'accept': 'image/*'
            })
        }


# Formulario de cajas misteriosas
class CajaMisteriosaForm(PrecioValidoMixin, forms.ModelForm):

    class Meta:
        model = CajaMisteriosa

        fields = [
            'nombre',
            'tipo',
            'genero',
            'descripcion',
            'precio',
            'cantidad',
            'cantidad_discos',
            'imagen',
            'productos_posibles',
            'activa'
        ]

        labels = {
            'nombre': 'Nombre de la caja',
            'tipo': 'Tipo de caja',
            'genero': 'Género musical',
            'descripcion': 'Descripción',
            'precio': 'Precio (MXN)',
            'cantidad': 'Existencias',
            'cantidad_discos': 'Discos por caja',
            'imagen': 'Imagen de la caja',
            'productos_posibles': 'Discos posibles',
            'activa': 'Caja disponible'
        }

        widgets = {
            'descripcion': forms.Textarea(attrs={
                'rows': 4
            }),
            'precio': forms.NumberInput(attrs={
                'min': '0.01',
                'step': '0.01'
            }),
            'cantidad': forms.NumberInput(attrs={
                'min': '0'
            }),
            'cantidad_discos': forms.NumberInput(attrs={
                'min': '1'
            }),
            'imagen': forms.ClearableFileInput(attrs={
                'accept': 'image/*'
            }),
            'productos_posibles': forms.CheckboxSelectMultiple()
        }


    def clean(self):
        datos = super().clean()

        tipo = datos.get('tipo')
        genero = (datos.get('genero') or '').strip()
        productos = datos.get('productos_posibles')
        cantidad_discos = datos.get('cantidad_discos')

        if tipo == 'genero':

            if not genero:
                self.add_error(
                    'genero',
                    'Escribe el género musical de la caja.'
                )

            if productos is not None and genero:
                for producto in productos:
                    if producto.genero.strip().casefold() != genero.casefold():
                        self.add_error(
                            'productos_posibles',
                            'Los discos deben pertenecer al género seleccionado.'
                        )
                        break

        elif tipo == 'aleatoria':
            datos['genero'] = ''

        if productos is not None and cantidad_discos is not None:
            if productos.count() < cantidad_discos:
                self.add_error(
                    'productos_posibles',
                    'Selecciona suficientes discos diferentes para la caja.'
                )

        return datos
