"""Comandos de gestión customizados para Bloque J."""

import csv
from datetime import datetime, timedelta
from pathlib import Path
import shutil

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from decimal import Decimal

from tienda.models import Categoria, Cliente, Pelicula, Alquiler, MetodoPago


class Command(BaseCommand):
    help = "Seed de datos de prueba"

    def add_arguments(self, parser):
        parser.add_argument(
            "--clientes",
            action="store_true",
            help="Crear clientes de prueba",
        )
        parser.add_argument(
            "--peliculas",
            action="store_true",
            help="Crear películas de prueba",
        )
        parser.add_argument(
            "--alquileres",
            action="store_true",
            help="Crear alquileres de prueba",
        )
        parser.add_argument(
            "--all",
            action="store_true",
            help="Crear todo",
        )

    def handle(self, *args, **options):
        should_create_clientes = options.get("clientes") or options.get("all")
        should_create_peliculas = options.get("peliculas") or options.get("all")
        should_create_alquileres = options.get("alquileres") or options.get("all")

        with transaction.atomic():
            if should_create_clientes:
                self._crear_clientes()

            if should_create_peliculas:
                self._crear_peliculas()

            if should_create_alquileres:
                self._crear_alquileres()

            self.stdout.write(self.style.SUCCESS("✓ Seed completado"))

    def _crear_clientes(self):
        """Crear clientes de prueba."""
        if Cliente.objects.count() > 0:
            self.stdout.write(self.style.WARNING("Clientes ya existen, omitiendo"))
            return

        clientes_data = [
            {"nombre": "Juan Pérez", "email": "juan@example.com", "telefono": "123456789", "dni": "12345678"},
            {"nombre": "María García", "email": "maria@example.com", "telefono": "987654321", "dni": "87654321"},
            {"nombre": "Carlos López", "email": "carlos@example.com", "telefono": "555444333", "dni": "55544433"},
        ]

        for data in clientes_data:
            Cliente.objects.create(**data)

        self.stdout.write(self.style.SUCCESS(f"✓ {len(clientes_data)} clientes creados"))

    def _crear_peliculas(self):
        """Crear películas de prueba."""
        if Pelicula.objects.count() > 0:
            self.stdout.write(self.style.WARNING("Películas ya existen, omitiendo"))
            return

        # Crear categorías
        categorias = [
            Categoria.objects.get_or_create(nombre="Acción")[0],
            Categoria.objects.get_or_create(nombre="Drama")[0],
            Categoria.objects.get_or_create(nombre="Comedia")[0],
        ]

        peliculas_data = [
            {"titulo": "Película 1", "anio": 2020, "categoria": categorias[0], "precio_alquiler": Decimal("2.50"), "stock": 5},
            {"titulo": "Película 2", "anio": 2021, "categoria": categorias[1], "precio_alquiler": Decimal("3.00"), "stock": 3},
            {"titulo": "Película 3", "anio": 2022, "categoria": categorias[2], "precio_alquiler": Decimal("2.00"), "stock": 7},
        ]

        for data in peliculas_data:
            Pelicula.objects.create(**data)

        self.stdout.write(self.style.SUCCESS(f"✓ {len(peliculas_data)} películas creadas"))

    def _crear_alquileres(self):
        """Crear alquileres de prueba."""
        clientes = Cliente.objects.all()
        peliculas = Pelicula.objects.all()

        if not clientes or not peliculas:
            self.stdout.write(self.style.WARNING("Se requieren clientes y películas"))
            return

        for i, cliente in enumerate(clientes):
            for j, pelicula in enumerate(peliculas):
                Alquiler.objects.get_or_create(
                    cliente=cliente,
                    pelicula=pelicula,
                    fecha_alquiler=timezone.localdate() - timedelta(days=10 - i - j),
                    defaults={
                        "precio": pelicula.precio_alquiler,
                        "pagado": i % 2 == 0,  # Alternado
                    },
                )

        self.stdout.write(self.style.SUCCESS("✓ Alquileres creados"))
