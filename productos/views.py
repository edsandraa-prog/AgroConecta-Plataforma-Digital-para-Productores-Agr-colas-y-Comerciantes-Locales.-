from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied

from .models import Producto
from .serializers import ProductoSerializer


class EsAgricultorOAdmin(permissions.BasePermission):

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True

        if not request.user or not request.user.is_authenticated:
            return False

        if request.user.is_staff:
            return True

        perfil = getattr(request.user, 'perfil', None)

        return perfil is not None and perfil.rol == 'AGRICULTOR'

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True

        return (
            request.user.is_staff
            or obj.agricultor_id == request.user.id
        )


class ProductoViewSet(viewsets.ModelViewSet):

    queryset = Producto.objects.all().order_by('-fecha_registro')
    serializer_class = ProductoSerializer
    permission_classes = [EsAgricultorOAdmin]

    def perform_create(self, serializer):
        serializer.save(agricultor=self.request.user)

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[permissions.IsAuthenticated],
        url_path='mis-productos'
    )
    def mis_productos(self, request):

        perfil = getattr(request.user, 'perfil', None)

        if not request.user.is_staff and (
            perfil is None or perfil.rol != 'AGRICULTOR'
        ):
            raise PermissionDenied(
                'Solo los agricultores pueden ver sus productos.'
            )

        productos = Producto.objects.filter(
            agricultor=request.user
        ).order_by('-fecha_registro')

        serializer = self.get_serializer(productos, many=True)

        return Response(serializer.data)