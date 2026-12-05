from django.contrib import admin
from django.utils.html import format_html
from .models import Producto


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):

    list_display = (
        'mostrar_imagen',
        'nombre',
        'categoria',
        'precio',
        'cantidad',
        'unidad',
        'disponible',
    )

    list_filter = ('categoria', 'disponible')

    search_fields = ('nombre', 'descripcion')

    readonly_fields = ('mostrar_imagen',)

    fields = (
        'nombre',
        'categoria',
        'descripcion',
        'precio',
        'cantidad',
        'unidad',
        'imagen',
        'mostrar_imagen',
        'disponible',
    )

    def mostrar_imagen(self, obj):
        if obj.imagen:
            return format_html(
                '<img src="{}" width="80" height="60" style="object-fit:cover;border-radius:8px;" />',
                obj.imagen.url
            )
        return "Sin imagen"

    mostrar_imagen.short_description = "Fotografía"