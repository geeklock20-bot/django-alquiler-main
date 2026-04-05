# API REST con DRF - Retos 11, 13, 25
from rest_framework import serializers
from tienda.models import Pelicula, Cliente, Alquiler, Categoria


class CategoriaSerializer(serializers.ModelSerializer):
    """Serializador básico (Reto 11)"""
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'descripcion']


class PeliculaSerializer(serializers.ModelSerializer):
    """Serializador complejo con validaciones (Reto 11)"""
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    precio_format = serializers.SerializerMethodField()
    
    class Meta:
        model = Pelicula
        fields = ['id', 'titulo', 'anio', 'categoria', 'categoria_nombre', 'precio_alquiler', 'precio_format']
    
    def get_precio_format(self, obj):
        """Formatea el precio"""
        return f'S/ {obj.precio_alquiler:.2f}'
    
    def validate_precio_alquiler(self, value):
        """Validación personalizada (Reto 11)"""
        if value <= 0:
            raise serializers.ValidationError('El precio debe ser mayor a 0')
        return value


class ClienteSerializer(serializers.ModelSerializer):
    """Serializador con nested relationships"""
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'email', 'telefono']


class AlquilerSerializer(serializers.ModelSerializer):
    """Serializador complejo con nested data"""
    pelicula_detail = PeliculaSerializer(source='pelicula', read_only=True)
    cliente_detail = ClienteSerializer(source='cliente', read_only=True)
    
    class Meta:
        model = Alquiler
        fields = ['id', 'cliente', 'cliente_detail', 'pelicula', 'pelicula_detail', 'fecha_alquiler', 'precio', 'pagado']
    
    def validate(self, data):
        """Validación a nivel de serializador"""
        if data.get('cliente_id') and data.get('pelicula_id'):
            # Validación personalizada
            pass
        return data
