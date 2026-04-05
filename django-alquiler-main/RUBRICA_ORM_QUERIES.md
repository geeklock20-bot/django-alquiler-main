# Rúbrica - ORM Queries (2 puntos)

## 3. ORM QUERIES (2 puntos)

ORM = Object Relational Mapping. Permite usar Python en lugar de SQL para consultar la BD.

Django ORM translate Python a SQL automáticamente. Ventajas:
- ✅ No necesitas conocer SQL
- ✅ Código seguro contra SQL Injection
- ✅ Funciona con cualquier BD (SQLite, PostgreSQL, MySQL)

---

## Ejemplo 1: FILTER (Filtrar registros)

### Caso de Uso: Buscar todos los alquileres NO pagados

**Código Python (Django ORM)**:
```python
# File: tienda/views.py (o shell interactivo)
from tienda.models import Alquiler

alquileres_pendientes = Alquiler.objects.filter(pagado=False)
print(alquileres_pendientes)
```

**SQL Equivalente** (lo que Django ejecuta internamente):
```sql
SELECT * FROM tienda_alquiler 
WHERE pagado = 0;  -- False = 0 en SQLite
```

**Resultado en Shell**:
```python
<QuerySet [<Alquiler: Alquiler: The Matrix - Juan Garcia>, 
           <Alquiler: Alquiler: Inception - Maria Lopez>]>

# Iterar sobre resultados
for alquiler in alquileres_pendientes:
    print(f"{alquiler.pelicula.titulo} - Cliente: {alquiler.cliente.nombre}")
```

**Salida**:
```
The Matrix - Cliente: Juan Garcia
Inception - Cliente: Maria Lopez
```

### Filtrar por múltiples condiciones:

```python
# Alquileres pagados después del 01/01/2024
Alquiler.objects.filter(pagado=True, fecha_alquiler__gte="2024-01-01")

# SQL:
# SELECT * FROM tienda_alquiler 
# WHERE pagado = 1 AND fecha_alquiler >= '2024-01-01';
```

---

## Ejemplo 2: ANNOTATE con COUNT (Contar relacionados)

### Caso de Uso: ¿Cuántas veces se alquiló cada película?

**Código Python**:
```python
from django.db.models import Count
from tienda.models import Pelicula

peliculas_con_conteo = Pelicula.objects.annotate(
    total_alquileres=Count('alquileres')  # Count() cuenta registros en tabla relacionada
)

for pelicula in peliculas_con_conteo:
    print(f"{pelicula.titulo}: {pelicula.total_alquileres} alquileres")
```

**SQL Equivalente**:
```sql
SELECT 
    p.id,
    p.titulo,
    COUNT(a.id) as total_alquileres
FROM tienda_pelicula p
LEFT JOIN tienda_alquiler a ON p.id = a.pelicula_id
GROUP BY p.id, p.titulo;
```

**Resultado en Shell**:
```
The Matrix: 5 alquileres
Inception: 3 alquileres
Avatar: 8 alquileres
```

### Uso en Admin (línea 45 en admin.py):

```python
class PeliculaAdmin(admin.ModelAdmin):
    list_display = ['titulo', 'veces_alquilada', 'ingresos_totales', 'stock']
    
    def veces_alquilada(self, obj):
        """Columna calculada: ¿Cuántas veces se alquiló esta película?"""
        # Usa ORM para contar alquileres
        count = obj.alquileres.count()  # SELECT COUNT(*) FROM tienda_alquiler WHERE pelicula_id = obj.id
        return f"{count} veces"
    veces_alquilada.short_description = "Veces alquilada"
```

---

## Ejemplo 3: AGGREGATE con SUM (Sumar valores)

### Caso de Uso: ¿Cuál es el total de ingresos del cliente "Juan Garcia"?

**Código Python**:
```python
from django.db.models import Sum
from tienda.models import Cliente

juan = Cliente.objects.get(nombre="Juan Garcia")

# Opción 1: Totales de sus alquileres
total_gastado = juan.alquileres.aggregate(
    total=Sum('precio')  # Sum() suma valores numéricos
)
print(f"Total gastado por {juan.nombre}: ${total_gastado['total']}")
```

**SQL Equivalente**:
```sql
SELECT SUM(a.precio) as total
FROM tienda_alquiler a
WHERE a.cliente_id = (SELECT id FROM tienda_cliente WHERE nombre = 'Juan Garcia');
```

**Resultado**:
```
Total gastado por Juan Garcia: $450.00
```

### Opción 2: Totales globales (sin filtrar cliente)

```python
from django.db.models import Sum, Count, Avg
from tienda.models import Alquiler

estadisticas = Alquiler.objects.filter(pagado=True).aggregate(
    total_ingresos=Sum('precio'),      # SUM(precio)
    cantidad_ventas=Count('id'),        # COUNT(*)
    precio_promedio=Avg('precio')       # AVG(precio)
)

print(f"Total ingresos: ${estadisticas['total_ingresos']}")
print(f"Cantidad de ventas: {estadisticas['cantidad_ventas']}")
print(f"Precio promedio: ${estadisticas['precio_promedio']}")
```

**SQL Equivalente**:
```sql
SELECT 
    SUM(precio) as total_ingresos,
    COUNT(*) as cantidad_ventas,
    AVG(precio) as precio_promedio
FROM tienda_alquiler
WHERE pagado = 1;
```

**Resultado**:
```
Total ingresos: $2500.50
Cantidad de ventas: 42
Precio promedio: $59.54
```

### Uso en Admin (línea 48 en admin.py):

```python
class PeliculaAdmin(admin.ModelAdmin):
    def ingresos_totales(self, obj):
        """Columna calculada: ¿Cuánto dinero generó esta película?"""
        total = obj.alquileres.filter(pagado=True).aggregate(
            total=Sum('precio')
        )['total'] or 0
        return f"${total:.2f}"
    ingresos_totales.short_description = "Ingresos totales"
```

---

## Ejemplo 4: FILTER + ANNOTATE (Combinar filtros con conteo)

### Caso de Uso: ¿Cuáles clientes alquilaron más de 5 películas?

**Código Python**:
```python
from django.db.models import Count
from tienda.models import Cliente

# 1. Annotate: Contar alquileres por cliente
# 2. Filter: Solo clientes con más de 5 alquileres
clientes_frecuentes = Cliente.objects.annotate(
    total_alquileres=Count('alquileres')
).filter(
    total_alquileres__gt=5  # __gt = greater than
)

for cliente in clientes_frecuentes:
    print(f"{cliente.nombre}: {cliente.total_alquileres} alquileres")
```

**SQL Equivalente**:
```sql
SELECT 
    c.id,
    c.nombre,
    COUNT(a.id) as total_alquileres
FROM tienda_cliente c
LEFT JOIN tienda_alquiler a ON c.id = a.cliente_id
GROUP BY c.id, c.nombre
HAVING COUNT(a.id) > 5;
```

---

## Ejemplo 5: SELECT_RELATED (Optimizar queries)

### Caso de Uso: Listar alquileres con datos de cliente y película

**❌ Ineficiente (N+1 problem)**:
```python
alquileres = Alquiler.objects.all()
for alquiler in alquileres:
    print(f"{alquiler.cliente.nombre} alquiló {alquiler.pelicula.titulo}")
    # Esto ejecuta 2 queries extras por cada alquiler!
    # Si hay 100 alquileres = 1 + 200 queries = MUY LENTO
```

**✅ Eficiente (select_related)**:
```python
alquileres = Alquiler.objects.select_related(
    'cliente',   # JOIN tienda_cliente
    'pelicula'   # JOIN tienda_pelicula
)
for alquiler in alquileres:
    print(f"{alquiler.cliente.nombre} alquiló {alquiler.pelicula.titulo}")
    # Solo 1 query grande con JOINS
    # Si hay 100 alquileres = 1 query (MUY RÁPIDO)
```

**SQL Equivalente**:
```sql
SELECT 
    a.*,
    c.id, c.nombre, c.email,    -- datos cliente
    p.id, p.titulo, p.anio        -- datos película
FROM tienda_alquiler a
INNER JOIN tienda_cliente c ON a.cliente_id = c.id
INNER JOIN tienda_pelicula p ON a.pelicula_id = p.id;
```

### Uso en Views (línea 62 en advanced_views.py):

```python
class AlquilerListView(ListView):
    model = Alquiler
    
    def get_queryset(self):
        return Alquiler.objects.select_related(
            'cliente',
            'pelicula'
        ).order_by('-fecha_alquiler')
```

---

## Referencia Rápida ORM

| Operación | ORM Django | SQL |
|-----------|-----------|-----|
| **SELECT all** | `Cliente.objects.all()` | `SELECT * FROM tienda_cliente;` |
| **WHERE** | `.filter(pagado=True)` | `WHERE pagado = 1` |
| **COUNT** | `.count()` | `COUNT(*)` |
| **SUM** | `Alquiler.objects.aggregate(Sum('precio'))` | `SUM(precio)` |
| **AVG** | `Alquiler.objects.aggregate(Avg('precio'))` | `AVG(precio)` |
| **GROUP BY + COUNT** | `.annotate(Count('alquileres'))` | `GROUP BY ... COUNT(*)` |
| **ORDER BY** | `.order_by('-fecha')` | `ORDER BY fecha DESC` |
| **LIMIT** | `[:5]` | `LIMIT 5` |
| **DISTINCT** | `.distinct()` | `DISTINCT` |
| **JOIN** | `.select_related('cliente')` | `INNER JOIN` |
| **LEFT JOIN** | `.prefetch_related('alquileres')` | `LEFT JOIN` |

---

## ✅ Validación Final en Shell

Ejecuta estos comandos para verificar:

```bash
python manage.py shell

>>> from tienda.models import Alquiler, Pelicula, Cliente
>>> from django.db.models import Count, Sum

# Query 1: Alquileres pendientes
>>> Alquiler.objects.filter(pagado=False).count()
5

# Query 2: Películas con conteo
>>> Pelicula.objects.annotate(total=Count('alquileres')).values('titulo', 'total')
<QuerySet [{'titulo': 'The Matrix', 'total': 5}, ...]>

# Query 3: Total ingresos
>>> Alquiler.objects.filter(pagado=True).aggregate(Sum('precio'))
{'precio__sum': Decimal('2500.50')}

>>> exit()
```

✅ **ORM queries validadas y funcionando**
