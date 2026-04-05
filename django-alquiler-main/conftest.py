# Configuración de Pytest - conftest.py
import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'alquiler_site.settings')
django.setup()

import pytest
from django.contrib.auth.models import User


@pytest.fixture
def usuario_test():
    """Fixture de usuario de prueba (Reto 23)"""
    return User.objects.create_user(
        username='test_user',
        email='test@example.com',
        password='test123456'
    )


@pytest.fixture
def cliente_test(db):
    """Fixture de cliente de prueba"""
    from tienda.models import Cliente
    return Cliente.objects.create(
        nombre='Cliente Test',
        email='cliente@example.com',
        telefono='123456789'
    )


@pytest.fixture
def categoria_test(db):
    """Fixture de categoría"""
    from tienda.models import Categoria
    return Categoria.objects.create(
        nombre='Test Category',
        descripcion='Categoría de prueba'
    )


@pytest.fixture
def pelicula_test(db, categoria_test):
    """Fixture de película"""
    from tienda.models import Pelicula
    return Pelicula.objects.create(
        titulo='Test Movie',
        anio=2024,
        categoria=categoria_test,
        precio_alquiler=5.00
    )


@pytest.fixture
def alquiler_test(db, cliente_test, pelicula_test):
    """Fixture de alquiler"""
    from tienda.models import Alquiler
    return Alquiler.objects.create(
        cliente=cliente_test,
        pelicula=pelicula_test,
        precio=pelicula_test.precio_alquiler
    )
