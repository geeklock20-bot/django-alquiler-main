"""Tests para Bloque I - Testing serio en Django."""

from decimal import Decimal
from django.test import TestCase, Client as DjangoTestClient
from django.contrib.auth.models import User
from django.urls import reverse

from tienda.models import Categoria, Cliente, Pelicula, Alquiler
from tienda.forms import ClienteForm, PeliculaForm, AlquilerCreateForm


class CategoriaModelTest(TestCase):
    """Tests para el modelo Categoria."""

    def setUp(self):
        self.categoria = Categoria.objects.create(nombre="Acción", descripcion="Películas de acción")

    def test_categoria_str(self):
        """Test del método __str__."""
        self.assertEqual(str(self.categoria), "Acción")

    def test_categoria_ordering(self):
        """Test del ordenamiento."""
        Categoria.objects.create(nombre="Drama")
        categorias = list(Categoria.objects.values_list("nombre", flat=True))
        self.assertEqual(categorias[0], "Acción")
        self.assertEqual(categorias[1], "Drama")


class ClienteModelTest(TestCase):
    """Tests para el modelo Cliente."""

    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre="Juan Pérez",
            email="juan@example.com",
            dni="12345678",
            telefono="123456789"
        )

    def test_cliente_creation(self):
        """Test de creación de cliente."""
        self.assertEqual(self.cliente.nombre, "Juan Pérez")
        self.assertTrue(self.cliente.is_active)

    def test_cliente_dni_validation(self):
        """Test de validación de DNI."""
        from django.core.exceptions import ValidationError
        cliente = Cliente(nombre="Test", dni="invalid")
        with self.assertRaises(ValidationError):
            cliente.full_clean()

    def test_cliente_email_unique(self):
        """Test de email única."""
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            Cliente.objects.create(nombre="Otro", email="juan@example.com")


class AlquilerIntegrationTest(TestCase):
    """Tests de integración para flujo de alquiler."""

    def setUp(self):
        self.user = User.objects.create_superuser("admin", "admin@test.com", "password")
        self.categoria = Categoria.objects.create(nombre="Test")
        self.pelicula = Pelicula.objects.create(
            titulo="Test", anio=2023, categoria=self.categoria,
            precio_alquiler=Decimal("2.00"), stock=5
        )
        self.cliente = Cliente.objects.create(nombre="Test", dni="77777777")

    def test_alquiler_workflow(self):
        """Test del flujo completo: crear -> pagar -> venta."""
        # Crear alquiler
        alquiler = Alquiler.objects.create(
            cliente=self.cliente,
            pelicula=self.pelicula,
            precio=self.pelicula.precio_alquiler
        )
        self.assertFalse(alquiler.pagado)

        # Marcar como pagado
        alquiler.marcar_pagado()
        self.assertTrue(alquiler.pagado)
        self.assertIsNotNone(alquiler.fecha_pago)

