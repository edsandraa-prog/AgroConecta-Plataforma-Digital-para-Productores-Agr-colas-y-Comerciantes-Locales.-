from django.contrib import admin
from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 1


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'comprador',
        'fecha_pedido',
        'direccion_entrega',
        'estado',
        'total',
    )

    list_filter = ('estado', 'fecha_pedido')

    search_fields = (
        'comprador__username',
        'direccion_entrega',
    )

    inlines = [DetallePedidoInline]


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):

    list_display = (
        'pedido',
        'producto',
        'cantidad',
        'precio_unitario',
    )