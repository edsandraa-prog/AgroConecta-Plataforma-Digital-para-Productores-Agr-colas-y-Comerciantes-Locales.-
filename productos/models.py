from django.db import models
from django.contrib.auth.models import User


class Producto(models.Model):

    CATEGORIAS = [
        ('QUINUA', 'Quinua'),
        ('PAPA', 'Papa'),
        ('OCA', 'Oca'),
        ('HABAS', 'Habas'),
        ('CEBADA', 'Cebada'),
        ('TRIGO', 'Trigo'),
        ('CHUÑO', 'Chuño'),
    ]

    agricultor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='productos',
        null=True,
        blank=True
    )

    nombre = models.CharField(max_length=150)
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    descripcion = models.TextField(blank=True)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    unidad = models.CharField(max_length=30, default='Kilogramos')
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    disponible = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nombre