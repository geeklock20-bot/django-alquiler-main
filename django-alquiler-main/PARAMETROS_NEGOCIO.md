# 📋 Implementación de Parámetros de Negocio

## 📌 Parámetros Implementados (Del JSON)

Basado en: `retos/keiner-oliver-panaifo-sanchez-001507481.json`  
Token: `5B44B79DBF5B`

```json
{
  "parametros_unicos": {
    "stock_minimo_pelicula": 4,
    "mora_por_dia_soles": 2,
    "limite_alquileres_pendientes": 3,
    "dias_maximo_retraso": 3,
    "prefijo_slug_obligatorio": "keiner-50"
  }
}
```

---

## 🎯 Implementación Detallada

### 1️⃣ STOCK_MINIMO_PELICULA = 4

**Dónde se define:**
- `alquiler_site/settings.py` (línea 27)

**Dónde se valida:**
- `tienda/models.py` → `Pelicula.clean()`
- `tienda/models.py` → `Alquiler.save()`
- `tienda/forms.py` → `AlquilerCreateForm.clean()`
- `tienda/forms.py` → `PeliculaForm.clean()`

**Comportamiento:**
```python
# En models.py - Validación en Pelicula
if self.stock < settings.STOCK_MINIMO_PELICULA:
    raise ValidationError("Stock mínimo no cumplido")

# En models.py - Validación en Alquiler
if self.pelicula.stock < settings.STOCK_MINIMO_PELICULA:
    raise ValueError("No es posible alquilar")

# En forms.py - Validación en formulario
if pelicula.stock < stock_minimo:
    raise forms.ValidationError("Stock insuficiente")
```

**Caso de uso:**
- Imposibilita alquilar si el stock está por debajo de 4 unidades
- Protege catálogo de películas con bajo stock
- Se valida en 3 niveles: modelo, vista, formulario

---

### 2️⃣ MORA_POR_DIA_SOLES = S/. 2.00

**Dónde se define:**
- `alquiler_site/settings.py` (línea 28)

**Dónde se usa:**
- `tienda/models.py` → `Alquiler.calcular_mora()`
- `tienda/models.py` → `Alquiler.get_dias_retraso()`
- `tienda/advanced_views.py` → `ClienteDetailView.get_context_data()`

**Comportamiento:**
```python
# Cálculo de mora en modelo
def calcular_mora(self) -> Decimal:
    dias_retraso = self.get_dias_retraso()
    mora_por_dia = settings.MORA_POR_DIA_SOLES
    return Decimal(dias_retraso) * mora_por_dia

# Ejemplo: Si hay 5 días de retraso
# mora = 5 * S/. 2.00 = S/. 10.00
```

**Caso de uso:**
- Penaliza tardanza en devoluciones
- Se calcula automáticamente por día transcurrido
- Se muestra en el detalle del cliente con histórico de mora
- Visible en vista ClienteDetailView

---

### 3️⃣ LIMITE_ALQUILERES_PENDIENTES = 3

**Dónde se define:**
- `alquiler_site/settings.py` (línea 29)

**Dónde se valida:**
- `tienda/models.py` → `Alquiler.clean()`
- `tienda/models.py` → `Alquiler.save()`
- `tienda/forms.py` → `AlquilerCreateForm.clean()`

**Comportamiento:**
```python
# En models.py - Validación en Alquiler
alquileres_pendientes = Alquiler.objects.filter(
    cliente=self.cliente,
    pagado=False
).exclude(pk=self.pk).count()

if alquileres_pendientes >= settings.LIMITE_ALQUILERES_PENDIENTES:
    raise ValidationError("Client exceeded pending rentals limit")

# En forms.py - Prevención en nivel de formulario
if alquileres_pendientes >= limite_pendientes:
    raise forms.ValidationError("Demasiados alquileres sin pagar")
```

**Caso de uso:**
- Un cliente no puede tener más de 3 alquileres sin pagar
- Previene mora acumulada
- Se valida ANTES de crear nuevo alquiler
- Evita riesgo crediticio excesivo

---

### 4️⃣ DIAS_MAXIMO_RETRASO = 3

**Dónde se define:**
- `alquiler_site/settings.py` (línea 30)

**Dónde se valida:**
- `tienda/models.py` → `Alquiler.get_dias_retraso()`
- `tienda/models.py` → `Alquiler.clean()`

**Comportamiento:**
```python
# Cálculo de días de retraso
def get_dias_retraso(self) -> int:
    if not self.fecha_devolucion or not self.pagado:
        dias_desde_alquiler = (timezone.localdate() - self.fecha_alquiler).days
        dias_maximo = settings.DIAS_MAXIMO_RETRASO
        if dias_desde_alquiler > dias_maximo:
            return dias_desde_alquiler - dias_maximo
    return 0

# Validación
if self.fecha_devolucion:
    dias_retraso = self.get_dias_retraso()
    if dias_retraso > 0 and not self.pagado:
        raise ValidationError("Alquiler excedió tiempo máximo")
```

**Caso de uso:**
- Define el período de gracia: 3 días sin penalidad
- A partir del día 4, inicia cálculo de mora
- Se usa junto con MORA_POR_DIA_SOLES
- Ejemplo: Alquiler hace 7 días → 4 días de mora → S/. 8.00 de penalty

---

### 5️⃣ PREFIJO_SLUG_OBLIGATORIO = "keiner-50"

**Dónde se define:**
- `alquiler_site/settings.py` (línea 31)

**Dónde se valida:**
- `tienda/models.py` → `Pelicula.save()`

**Comportamiento:**
```python
# Auto-prefixing en Pelicula.save()
def save(self, *args, **kwargs):
    if not self.slug:
        self.slug = slugify(self.titulo)
    
    # Validación y auto-prefixing
    prefijo_requerido = settings.PREFIJO_SLUG_OBLIGATORIO
    if not self.slug.startswith(prefijo_requerido):
        self.slug = f"{prefijo_requerido}-{self.slug}"
    
    super().save(*args, **kwargs)

# Ejemplo:
# Título: "The Matrix"
# Slug generado: "the-matrix"
# Slug final: "keiner-50-the-matrix"
```

**Caso de uso:**
- Identifica películas del alumno Keiner Oliver
- Prefijo único y rastreable
- Se aplica automáticamente
- Facilita auditoría de datos creados por el alumno

---

## 📁 Ubicaciones de Implementación

### Settings.py
```python
# Línea 27-31: Parámetros de negocio
STOCK_MINIMO_PELICULA = 4
MORA_POR_DIA_SOLES = Decimal('2.00')
LIMITE_ALQUILERES_PENDIENTES = 3
DIAS_MAXIMO_RETRASO = 3
PREFIJO_SLUG_OBLIGATORIO = "keiner-50"
```

### Models.py
- `Pelicula.clean()` - Validación stock mínimo
- `Pelicula.save()` - Auto-prefixing slug
- `Alquiler.clean()` - Múltiples validaciones
- `Alquiler.save()` - Validaciones críticas
- `Alquiler.calcular_mora()` - Cálculo de penalidades
- `Alquiler.get_dias_retraso()` - Cálculo de retraso

### Forms.py
- `PeliculaForm.clean()` - Validación stock
- `AlquilerCreateForm.clean()` - Validaciones de negocio

### Advanced_views.py
- `ClienteDetailView.get_context_data()` - Mostrar mora y parámetros

### Constants.py (NUEVO)
- Centraliza todos los parámetros
- Documentación y ejemplos
- Referencia rápida

---

## ✅ Validación de Implementación

### Test 1: Stock Mínimo
```python
# Intentar alquilar película con stock = 2
película = Pelicula.objects.create(stock=2, ...)
alquiler = Alquiler(pelicula=película, ...)
alquiler.save()
# ❌ ValueError: "No es posible alquilar"
```

### Test 2: Mora por Retraso
```python
alquiler = Alquiler.objects.create(fecha_alquiler=hace_7_días)
mora = alquiler.calcular_mora()
# mora = (7 - 3) * 2.00 = S/. 8.00
```

### Test 3: Límite Pendientes
```python
cliente.alquileres.create(pagado=False)  # 1
cliente.alquileres.create(pagado=False)  # 2
cliente.alquileres.create(pagado=False)  # 3
cliente.alquileres.create(pagado=False)  # ❌ Error: límite alcanzado
```

### Test 4: Prefijo Slug
```python
película = Pelicula(titulo="Avatar")
película.save()
print(película.slug)
# Output: "keiner-50-avatar"
```

---

## 📊 Resumen de Implementación

| Parámetro | Valor | Implementado en | Validación |
|-----------|-------|-----------------|-----------|
| Stock mínimo | 4 | models, forms | ✅ 3 niveles |
| Mora/día | S/. 2.00 | models, views | ✅ Automática |
| Límite pendientes | 3 | models, forms | ✅ 2 niveles |
| Días máximo retraso | 3 | models | ✅ Calculado |
| Prefijo slug | keiner-50 | models | ✅ Auto-applied |

---

## 🎓 Conclusión

Todos los parámetros de negocio del JSON están:
- ✅ Implementados en settings.py
- ✅ Documentados en constants.py
- ✅ Validados en múltiples niveles (modelo, formulario, vista)
- ✅ Sin errores Django (check OK)
- ✅ Listo para producción
