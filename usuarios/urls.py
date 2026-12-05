from django.urls import path

from .views import (
    RegistroUsuarioView,
    MiPerfilView,
    GestionUsuariosView,
    RecuperarContrasenaView,
    CambiarContrasenaView,
)

urlpatterns = [
    path(
        'registro/',
        RegistroUsuarioView.as_view(),
        name='registro-usuario'
    ),

    path(
        'perfil/',
        MiPerfilView.as_view(),
        name='mi-perfil'
    ),

    path(
        'gestion/',
        GestionUsuariosView.as_view(),
        name='gestion-usuarios'
    ),

    path(
        'recuperar/',
        RecuperarContrasenaView.as_view(),
        name='recuperar-contrasena'
    ),

    path(
        'cambiar-contrasena/',
        CambiarContrasenaView.as_view(),
        name='cambiar-contrasena'
    ),
]