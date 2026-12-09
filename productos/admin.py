from django.contrib import admin
from django import forms

from .models import Producto, Promocion, CajaMisteriosa


# Productos musicales
@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'artista',
        'genero',
        'precio',
        'cantidad',
        'estado'
    )

    search_fields = (
        'nombre',
        'artista',
        'genero'
    )

    list_filter = (
        'genero',
        'estado'
    )


# Promociones
@admin.register(Promocion)
class PromocionAdmin(admin.ModelAdmin):

    list_display = (
        'nombre',
        'producto',
        'descuento',
        'fecha_inicio',
        'fecha_fin',
        'activa',
        'vigente'
    )

    search_fields = (
        'nombre',
        'producto__nombre',
        'producto__artista'
    )

    list_filter = (
        'activa',
        'fecha_inicio',
        'fecha_fin'
    )

    @admin.display(boolean=True, description='Vigente')
    def vigente(self, obj):
        return obj.esta_vigente()


# Validar configuración de cajas
class CajaMisteriosaAdminForm(forms.ModelForm):

    class Meta:
        model = CajaMisteriosa
        fields = '__all__'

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
                    'Selecciona el género musical de la caja.'
                )

            if productos is not None and genero:

                generos_invalidos = [
                    producto.nombre
                    for producto in productos
                    if producto.genero.casefold() != genero.casefold()
                ]

                if generos_invalidos:
                    self.add_error(
                        'productos_posibles',
                        'Todos los discos seleccionados deben '
                        'pertenecer al género de la caja.'
                    )

        elif tipo == 'aleatoria':

            # No requiere género específico
            datos['genero'] = ''

        if (
            productos is not None
            and cantidad_discos is not None
            and cantidad_discos > productos.count()
        ):
            self.add_error(
                'productos_posibles',
                'Selecciona al menos tantos discos diferentes '
                'como la cantidad que contiene cada caja.'
            )

        return datos


# Cajas misteriosas
@admin.register(CajaMisteriosa)
class CajaMisteriosaAdmin(admin.ModelAdmin):

    form = CajaMisteriosaAdminForm

    list_display = (
        'nombre',
        'tipo',
        'genero',
        'precio',
        'cantidad',
        'cantidad_discos',
        'activa'
    )

    search_fields = (
        'nombre',
        'genero'
    )

    list_filter = (
        'tipo',
        'genero',
        'activa'
    )

    filter_horizontal = (
        'productos_posibles',
    )

    fieldsets = (
        (
            'Información de la caja',
            {
                'fields': (
                    'nombre',
                    'tipo',
                    'genero',
                    'descripcion',
                    'imagen'
                )
            }
        ),
        (
            'Precio e inventario',
            {
                'fields': (
                    'precio',
                    'cantidad',
                    'cantidad_discos',
                    'activa'
                )
            }
        ),
        (
            'Discos disponibles para la caja',
            {
                'fields': (
                    'productos_posibles',
                )
            }
        )
    )
