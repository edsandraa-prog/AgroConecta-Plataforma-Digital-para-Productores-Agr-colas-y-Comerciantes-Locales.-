from django.db import models
from django.contrib.auth.models import User


class Perfil(models.Model):

    ROLES = [
        ('AGRICULTOR', 'Agricultor'),
        ('COMPRADOR', 'Comprador'),
        ('ADMINISTRADOR', 'Administrador'),
        ('REPARTIDOR', 'Repartidor'),
    ]

    usuario = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='perfil'
    )

    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='COMPRADOR'
    )

    telefono = models.CharField(
        max_length=15,
        blank=True
    )

    direccion = models.CharField(
        max_length=200,
        blank=True
    )

    fecha_registro = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f'{self.usuario.username} - {self.rol}'