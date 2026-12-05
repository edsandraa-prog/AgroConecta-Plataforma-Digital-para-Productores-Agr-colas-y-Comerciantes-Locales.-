from pathlib import Path

from django.conf import settings
from django.http import HttpResponse, Http404


# Ruta de la carpeta frontend
FRONTEND_DIR = Path(settings.BASE_DIR).parent / "frontend"


# Páginas permitidas del sistema
PAGINAS = [
    "index.html",
    "login.html",
    "registro.html",
    "recuperar.html",
    "nueva-contrasena.html",
    "agricultor.html",
    "comprador.html",
    "administrador.html",
    "repartidor.html",
]


def mostrar_pagina(request, pagina="index.html"):

    # Comprobar que la página esté permitida
    if pagina not in PAGINAS:
        raise Http404("Página no encontrada")

    # Obtener la ubicación del archivo
    archivo = FRONTEND_DIR / pagina

    # Comprobar que el archivo exista
    if not archivo.is_file():
        raise Http404("No se encontró el archivo solicitado")

    # Leer el contenido HTML
    contenido = archivo.read_bytes()

    # Mostrar la página en el navegador
    return HttpResponse(
        contenido,
        content_type="text/html; charset=utf-8"
    )