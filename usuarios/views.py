from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode

from rest_framework import generics, permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.authentication import JWTAuthentication

from .models import Perfil
from .serializers import RegistroUsuarioSerializer


class RegistroUsuarioView(generics.CreateAPIView):
    serializer_class = RegistroUsuarioSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAdminUser]


class MiPerfilView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        usuario = request.user

        if usuario.is_staff:
            rol = 'ADMINISTRADOR'
        else:
            perfil = getattr(usuario, 'perfil', None)

            if perfil is None:
                return Response(
                    {'error': 'El usuario no tiene un perfil registrado.'},
                    status=status.HTTP_404_NOT_FOUND
                )

            rol = perfil.rol

        perfil = getattr(usuario, 'perfil', None)

        return Response({
            'id': usuario.id,
            'username': usuario.username,
            'nombre': usuario.first_name,
            'apellido': usuario.last_name,
            'email': usuario.email,
            'telefono': perfil.telefono if perfil else '',
            'direccion': perfil.direccion if perfil else '',
            'rol': rol
        })


class GestionUsuariosView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        usuarios = User.objects.filter(
            perfil__rol__in=[
                'AGRICULTOR',
                'COMPRADOR',
                'REPARTIDOR'
            ]
        ).select_related('perfil').order_by('id')

        datos = []

        for usuario in usuarios:
            datos.append({
                'id': usuario.id,
                'username': usuario.username,
                'nombre': usuario.first_name,
                'apellido': usuario.last_name,
                'email': usuario.email,
                'rol': usuario.perfil.rol,
                'telefono': usuario.perfil.telefono,
                'direccion': usuario.perfil.direccion,
                'activo': usuario.is_active
            })

        return Response(datos)

    def post(self, request):
        serializer = RegistroUsuarioSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        usuario = serializer.save()

        return Response({
            'mensaje': 'Usuario registrado correctamente.',
            'id': usuario.id,
            'username': usuario.username,
            'rol': usuario.perfil.rol
        }, status=status.HTTP_201_CREATED)


# SOLICITAR RECUPERACIÓN DE CONTRASEÑA
class RecuperarContrasenaView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        email = request.data.get('email', '').strip()

        if not email:
            return Response(
                {'error': 'Ingresa tu correo electrónico.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        usuario = User.objects.filter(
            email__iexact=email,
            is_active=True
        ).first()

        # No revelamos si el correo está registrado.
        if usuario and usuario.email:
            uid = urlsafe_base64_encode(force_bytes(usuario.pk))
            token = default_token_generator.make_token(usuario)

            enlace = request.build_absolute_uri(
                '/nueva-contrasena.html'
            ) + f'?uid={uid}&token={token}'

            mensaje = (
                f'Hola {usuario.first_name or usuario.username},\n\n'
                'Recibimos una solicitud para cambiar tu contraseña '
                'de AgroConecta Puno.\n\n'
                f'Abre este enlace para crear una nueva contraseña:\n{enlace}\n\n'
                'Este enlace vence en una hora. Si no solicitaste el cambio, '
                'ignora este mensaje.'
            )

            send_mail(
                subject='Recuperación de contraseña - AgroConecta Puno',
                message=mensaje,
                from_email=None,
                recipient_list=[usuario.email],
                fail_silently=False
            )

        return Response({
            'mensaje': (
                'Si el correo está registrado, recibirás las instrucciones '
                'para recuperar tu contraseña.'
            )
        }, status=status.HTTP_200_OK)


# CONFIRMAR Y CAMBIAR CONTRASEÑA
class CambiarContrasenaView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        uid = request.data.get('uid', '')
        token = request.data.get('token', '')
        password = request.data.get('password', '')

        if not uid or not token or not password:
            return Response(
                {'error': 'Faltan datos para cambiar la contraseña.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            id_usuario = force_str(urlsafe_base64_decode(uid))
            usuario = User.objects.get(pk=id_usuario, is_active=True)
        except (TypeError, ValueError, OverflowError, User.DoesNotExist):
            return Response(
                {'error': 'El enlace no es válido o ha vencido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not default_token_generator.check_token(usuario, token):
            return Response(
                {'error': 'El enlace no es válido o ha vencido.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            validate_password(password, user=usuario)
        except ValidationError as errores:
            return Response(
                {'error': list(errores.messages)},
                status=status.HTTP_400_BAD_REQUEST
            )

        usuario.set_password(password)
        usuario.save()

        return Response({
            'mensaje': 'Tu contraseña se cambió correctamente. Ya puedes iniciar sesión.'
        }, status=status.HTTP_200_OK)