# Managers y QuerySets Personalizados - Retos 2, 9, 14
from django.db import models
from django.db.models import Q, F, Count, Avg, Sum


class CustomQuerySet(models.QuerySet):
    """QuerySet con métodos personalizados (Reto 9)"""
    
    def activos(self):
        """Filtra solo registros no eliminados"""
        return self.filter(is_deleted=False)
    
    def con_promedio(self):
        """Agrega promedio de rating (Reto 2)"""
        return self.annotate(
            promedio_rating=Avg('rating'),
            total_votos=Count('numero_votos')
        )
    
    def buscar(self, query):
        """Búsqueda avanzada con Q (Reto 2)"""
        return self.filter(
            Q(titulo__icontains=query) |
            Q(descripcion__icontains=query)
        )
    
    def filtro_personalizado(self, **kwargs):
        """Filtro personalizado reutilizable (Reto 14)"""
        queryset = self
        
        if 'precio_min' in kwargs:
            queryset = queryset.filter(precio_alquiler__gte=kwargs['precio_min'])
        
        if 'precio_max' in kwargs:
            queryset = queryset.filter(precio_alquiler__lte=kwargs['precio_max'])
        
        if 'categoria' in kwargs:
            queryset = queryset.filter(categoria__nombre=kwargs['categoria'])
        
        return queryset


class CustomManager(models.Manager):
    """Manager con métodos personalizados (Reto 9)"""
    
    def get_queryset(self):
        return CustomQuerySet(self.model, using=self._db)
    
    def activos(self):
        return self.get_queryset().activos()
    
    def con_promedio(self):
        return self.get_queryset().con_promedio()
    
    def buscar(self, query):
        return self.get_queryset().buscar(query)
    
    def filtro_personalizado(self, **kwargs):
        return self.get_queryset().filtro_personalizado(**kwargs)
    
    def estadisticas(self):
        """Calcula estadísticas (Reto 34 - Análisis de datos)"""
        return self.aggregate(
            total=Count('id'),
            promedio_precio=Avg('precio_alquiler'),
            suma_votos=Sum('numero_votos'),
            promedio_rating=Avg('rating')
        )
