from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
)

from .frontend_views import mostrar_pagina


urlpatterns = [

    # Página principal
    path('', mostrar_pagina, name='inicio'),

    # Páginas del frontend
    path(
        'login.html',
        mostrar_pagina,
        {'pagina': 'login.html'}
    ),

    path(
        'registro.html',
        mostrar_pagina,
        {'pagina': 'registro.html'}
    ),

    path(
        'recuperar.html',
        mostrar_pagina,
        {'pagina': 'recuperar.html'}
    ),

    path(
        'nueva-contrasena.html',
        mostrar_pagina,
        {'pagina': 'nueva-contrasena.html'}
    ),

    path(
        'agricultor.html',
        mostrar_pagina,
        {'pagina': 'agricultor.html'}
    ),

    path(
        'comprador.html',
        mostrar_pagina,
        {'pagina': 'comprador.html'}
    ),

    path(
        'administrador.html',
        mostrar_pagina,
        {'pagina': 'administrador.html'}
    ),

    path(
        'repartidor.html',
        mostrar_pagina,
        {'pagina': 'repartidor.html'}
    ),

    # Administración de Django
    path('admin/', admin.site.urls),

    # API de productos
    path('api/', include('productos.urls')),

    # API de pedidos
    path('api/', include('pedidos.urls')),

    # API de usuarios
    path('api/usuarios/', include('usuarios.urls')),

    # Autenticación JWT
    path(
        'api/token/',
        TokenObtainPairView.as_view(),
        name='token_obtain_pair'
    ),

    path(
        'api/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    # Documentación de la API
    path(
        'api/schema/',
        SpectacularAPIView.as_view(),
        name='schema'
    ),

    path(
        'api/docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),
]


# Archivos multimedia
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )