from rest_framework import mixins, viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from django.contrib.auth.models import User

from .models import Pedido
from .serializers import PedidoSerializer


class EsComprador(permissions.BasePermission):

    def has_permission(self, request, view):

        if not request.user.is_authenticated:
            return False

        perfil = getattr(request.user, 'perfil', None)

        return (
            perfil is not None
            and perfil.rol == 'COMPRADOR'
        )


class PedidoViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet
):

    serializer_class = PedidoSerializer

    def get_permissions(self):

        if self.action == 'create':
            return [EsComprador()]

        return [permissions.IsAuthenticated()]

    def get_queryset(self):

        usuario = self.request.user

        if usuario.is_staff:
            return Pedido.objects.all().order_by('-fecha_pedido')

        perfil = getattr(usuario, 'perfil', None)

        if perfil and perfil.rol == 'REPARTIDOR':
            return Pedido.objects.filter(
                repartidor=usuario
            ).order_by('-fecha_pedido')

        return Pedido.objects.filter(
            comprador=usuario
        ).order_by('-fecha_pedido')

    # ADMINISTRADOR: asignar un repartidor
    @action(
        detail=True,
        methods=['patch'],
        url_path='asignar-repartidor'
    )
    def asignar_repartidor(self, request, pk=None):

        if not request.user.is_staff:
            raise PermissionDenied(
                'Solo el administrador puede asignar repartidores.'
            )

        pedido = self.get_object()

        repartidor_id = request.data.get('repartidor_id')

        if not repartidor_id:
            return Response(
                {'error': 'Debes seleccionar un repartidor.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            repartidor = User.objects.get(
                id=repartidor_id,
                is_active=True
            )
        except User.DoesNotExist:
            return Response(
                {'error': 'El repartidor no existe.'},
                status=status.HTTP_404_NOT_FOUND
            )

        perfil = getattr(repartidor, 'perfil', None)

        if perfil is None or perfil.rol != 'REPARTIDOR':
            return Response(
                {'error': 'El usuario seleccionado no tiene el rol de repartidor.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        pedido.repartidor = repartidor
        pedido.estado = 'ASIGNADO'
        pedido.save()

        return Response({
            'mensaje': 'Repartidor asignado correctamente.',
            'pedido_id': pedido.id,
            'repartidor': repartidor.username,
            'estado': pedido.estado
        })

    # REPARTIDOR: actualizar estado de entrega
    @action(
        detail=True,
        methods=['patch'],
        url_path='actualizar-estado'
    )
    def actualizar_estado(self, request, pk=None):

        pedido = self.get_object()

        usuario = request.user

        if not usuario.is_staff and pedido.repartidor_id != usuario.id:
            raise PermissionDenied(
                'No tienes permiso para modificar esta entrega.'
            )

        nuevo_estado = request.data.get('estado')

        estados_permitidos = [
            'EN_CAMINO',
            'ENTREGADO'
        ]

        if nuevo_estado not in estados_permitidos:
            return Response(
                {'error': 'Estado de entrega no válido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        pedido.estado = nuevo_estado
        pedido.save()

        return Response({
            'mensaje': 'Estado actualizado correctamente.',
            'pedido_id': pedido.id,
            'estado': pedido.estado
        })