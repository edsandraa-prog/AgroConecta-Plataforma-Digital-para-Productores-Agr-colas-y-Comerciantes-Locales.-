from rest_framework import serializers
from django.db import transaction

from .models import Pedido, DetallePedido
from productos.models import Producto


class DetallePedidoSerializer(serializers.ModelSerializer):

    producto_nombre = serializers.CharField(
        source='producto.nombre',
        read_only=True
    )

    class Meta:
        model = DetallePedido
        fields = [
            'id',
            'producto',
            'producto_nombre',
            'cantidad',
            'precio_unitario',
        ]
        read_only_fields = ['precio_unitario']


class PedidoSerializer(serializers.ModelSerializer):

    detalles = DetallePedidoSerializer(many=True)

    comprador_nombre = serializers.CharField(
        source='comprador.username',
        read_only=True
    )

    comprador_telefono = serializers.CharField(
        source='comprador.perfil.telefono',
        read_only=True
    )

    repartidor_nombre = serializers.CharField(
        source='repartidor.username',
        read_only=True,
        allow_null=True
    )

    class Meta:
        model = Pedido
        fields = [
            'id',
            'comprador',
            'comprador_nombre',
            'comprador_telefono',
            'repartidor',
            'repartidor_nombre',
            'fecha_pedido',
            'direccion_entrega',
            'estado',
            'total',
            'detalles',
        ]

        read_only_fields = [
            'comprador',
            'repartidor',
            'fecha_pedido',
            'estado',
            'total',
        ]

    def create(self, validated_data):

        detalles_data = validated_data.pop('detalles')

        with transaction.atomic():

            pedido = Pedido.objects.create(
                comprador=self.context['request'].user,
                **validated_data
            )

            total = 0

            for detalle in detalles_data:

                producto = Producto.objects.select_for_update().get(
                    id=detalle['producto'].id
                )

                cantidad = detalle['cantidad']

                if not producto.disponible:
                    raise serializers.ValidationError(
                        f'El producto {producto.nombre} no está disponible.'
                    )

                if cantidad <= 0 or cantidad > producto.cantidad:
                    raise serializers.ValidationError(
                        f'Cantidad no válida para {producto.nombre}.'
                    )

                precio = producto.precio

                DetallePedido.objects.create(
                    pedido=pedido,
                    producto=producto,
                    cantidad=cantidad,
                    precio_unitario=precio
                )

                producto.cantidad -= cantidad

                if producto.cantidad == 0:
                    producto.disponible = False

                producto.save()

                total += cantidad * precio

            pedido.total = total
            pedido.save()

        return pedido