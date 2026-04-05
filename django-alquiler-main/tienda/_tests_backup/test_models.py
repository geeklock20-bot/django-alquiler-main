# Tests de Ejemplo - Retos 17, 23, 89, 90, 91
import pytest
from django.test import TestCase, Client
from tienda.models import Categoria, Pelicula, Cliente, Alquiler
from django.contrib.auth.models import User


@pytest.mark.django_db
class TestModels(TestCase):
    """Tests de modelos (Reto 17)"""
    
    def setUp(self):
        """Fixture de setup (Reto 23)"""
        self.categoria = Categoria.objects.create(nombre='Acción', descripcion='Películas de acción')
        self.pelicula = Pelicula.objects.create(
            titulo='Matrix',
            anio=1999,
            categoria=self.categoria,
            precio_alquiler=5.00
        )
        self.cliente = Cliente.objects.create(
            nombre='Juan Pérez',
            email='juan@example.com',
            telefono='123456789'
        )
    
    def test_crear_categoria(self):
        """Test de creación de categoría (Reto 17)"""
        assert self.categoria.nombre == 'Acción'
    
    def test_crear_pelicula(self):
        """Test de creación de película"""
        assert self.pelicula.precio_alquiler == 5.00
        assert self.pelicula.categoria == self.categoria
    
    def test_alquiler_creation(self):
        """Test de creación de alquiler (Reto 17)"""
        alquiler = Alquiler.objects.create(
            cliente=self.cliente,
            pelicula=self.pelicula,
            precio=self.pelicula.precio_alquiler
        )
        assert alquiler.pagado == False


@pytest.mark.django_db
class TestViews(TestCase):
    """Tests de vistas (Reto 89)"""
    
    def setUp(self):
        self.client = Client()
        self.usuario = User.objects.create_user(username='test', password='test')
    
    def test_index_view(self):
        """Test de vista index (Reto 89)"""
        response = self.client.get('/')
        assert response.status_code == 200


@pytest.mark.django_db
class TestSecurity(TestCase):
    """Tests de seguridad (Reto 91)"""
    
    def test_autenticacion_requerida(self):
        """Test que requiere autenticación (Reto 91)"""
        response = self.client.get('/admin/')
        assert response.status_code == 302  # Redirect
