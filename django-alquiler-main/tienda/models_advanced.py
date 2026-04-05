# Models Avanzados - Retos 1, 21, 40, 42
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal

class AuditableModel(models.Model):
    """Mixin para auditoría de cambios (Reto 41)"""
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey('auth.User', null=True, on_delete=models.SET_NULL, related_name='%(class)s_created')
    updated_by = models.ForeignKey('auth.User', null=True, on_delete=models.SET_NULL, related_name='%(class)s_updated')
    
    class Meta:
        abstract = True


class SoftDeleteModel(models.Model):
    """Mixin para soft delete (Reto 42)"""
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey('auth.User', null=True, on_delete=models.SET_NULL, blank=True)
    
    objects = models.Manager()  # Default manager (includes deleted)
    
    class Meta:
        abstract = True


class VersionedModel(models.Model):
    """Mixin para versionado (Reto 40)"""
    version = models.PositiveIntegerField(default=1)
    
    def create_version(self):
        """Crea una versión histórica"""
        pass
    
    class Meta:
        abstract = True


# Ejemplo: Categoria mejorada con validaciones complejas (Reto 1)
class CategoriaAvanzada(AuditableModel, SoftDeleteModel, VersionedModel):
    """
    Categoria con validaciones complejas
    - Reto 1: Validaciones complejas
    - Reto 21: Herencia de modelos
    - Reto 40: Versionado
    - Reto 42: Soft delete
    """
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)
    slug = models.SlugField(unique=True, max_length=100)
    
    # Campos adicionales
    es_activa = models.BooleanField(default=True)
    orden = models.PositiveIntegerField(default=0)
    
    class Meta:
        ordering = ['orden', 'nombre']
        verbose_name_plural = 'Categorias Avanzadas'
    
    def clean(self):
        """Validaciones complejas a nivel de modelo"""
        from django.core.exceptions import ValidationError
        # Validación personalizada
        if len(self.nombre) < 3:
            raise ValidationError('El nombre debe tener al menos 3 caracteres')


# Ejemplo: Pelicula mejorada (Reto 1)
class PeliculaAvanzada(AuditableModel, SoftDeleteModel):
    """
    Película con validaciones y características avanzadas
    """
    titulo = models.CharField(max_length=200)
    anio = models.PositiveIntegerField(validators=[MinValueValidator(1900)])
    categoria = models.ForeignKey(CategoriaAvanzada, on_delete=models.PROTECT, related_name='peliculas_avanzadas')
    precio_alquiler = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    
    # Campos adicionales para validaciones complejas
    rating = models.FloatField(default=0, validators=[MinValueValidator(0), ])
    numero_votos = models.PositiveIntegerField(default=0)
    estado = models.CharField(
        max_length=20,
        choices=[
            ('disponible', 'Disponible'),
            ('no_disponible', 'No Disponible'),
            ('renta', 'En Renta'),
        ],
        default='disponible'
    )
    
    class Meta:
        ordering = ['-anio', 'titulo']
        unique_together = [('titulo', 'anio')]
    
    def clean(self):
        """Validaciones complejas"""
        from django.core.exceptions import ValidationError
        if self.rating < 0 or self.rating > 10:
            raise ValidationError('El rating debe estar entre 0 y 10')
        if self.numero_votos < 0:
            raise ValidationError('El número de votos no puede ser negativo')
    
    def __str__(self):
        return f'{self.titulo} ({self.anio})'
