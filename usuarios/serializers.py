from django.contrib.auth.models import User
from rest_framework import serializers
from django.db import transaction

from .models import Perfil


class RegistroUsuarioSerializer(serializers.Serializer):

    username = serializers.CharField(max_length=150)
    email = serializers.EmailField()
    password = serializers.CharField(
        write_only=True,
        min_length=8
    )
    first_name = serializers.CharField(max_length=150)
    last_name = serializers.CharField(max_length=150)

    rol = serializers.ChoiceField(
        choices=[
            ('AGRICULTOR', 'Agricultor'),
            ('COMPRADOR', 'Comprador'),
            ('REPARTIDOR', 'Repartidor'),
        ]
    )

    telefono = serializers.CharField(
        max_length=15,
        required=False,
        allow_blank=True
    )

    direccion = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True
    )

    def validate_username(self, value):
        value = value.strip()

        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError(
                'Este nombre de usuario ya está registrado.'
            )

        return value

    @transaction.atomic
    def create(self, validated_data):

        rol = validated_data.pop('rol')
        telefono = validated_data.pop('telefono', '')
        direccion = validated_data.pop('direccion', '')
        password = validated_data.pop('password')

        usuario = User.objects.create_user(
            password=password,
            **validated_data
        )

        Perfil.objects.create(
            usuario=usuario,
            rol=rol,
            telefono=telefono,
            direccion=direccion
        )

        return usuario