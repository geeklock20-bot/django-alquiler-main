"""
Constantes y parámetros de negocio del sistema de alquiler de películas.

Estos parámetros provienen del JSON de configuración única asignada
al alumno y se centralizan aquí para fácil auditoría y modificación.

Archivo: retos/keiner-oliver-panaifo-sanchez-001507481.json
Token: 5B44B79DBF5B
"""

from django.conf import settings
from decimal import Decimal

# ═══════════════════════════════════════════════════════════════════════════
# PARÁMETROS ÚNICOS DE NEGOCIO (Del JSON de asignación)
# ═══════════════════════════════════════════════════════════════════════════

# Stock mínimo requerido para permitir un alquiler
STOCK_MINIMO_PELICULA = getattr(settings, 'STOCK_MINIMO_PELICULA', 4)

# Multa por cada día de retraso en la devolución (en soles peruanos)
MORA_POR_DIA_SOLES = getattr(settings, 'MORA_POR_DIA_SOLES', Decimal('2.00'))

# Máximo número de alquileres sin pagar que puede tener un cliente
LIMITE_ALQUILERES_PENDIENTES = getattr(settings, 'LIMITE_ALQUILERES_PENDIENTES', 3)

# Máximo número de días que se permite retraso en devolución sin mora
DIAS_MAXIMO_RETRASO = getattr(settings, 'DIAS_MAXIMO_RETRASO', 3)

# Prefijo obligatorio que deben tener todos los slugs de películas
PREFIJO_SLUG_OBLIGATORIO = getattr(settings, 'PREFIJO_SLUG_OBLIGATORIO', 'keiner-50')

# ═══════════════════════════════════════════════════════════════════════════
# PARÁMETROS ADICIONALES DE NEGOCIO
# ═══════════════════════════════════════════════════════════════════════════

# Precio mínimo permitido para alquiler de película
PRECIO_MINIMO_ALQUILER = getattr(settings, 'PRECIO_MINIMO_ALQUILER', Decimal('0.50'))

# ═══════════════════════════════════════════════════════════════════════════
# DICCIONARIO DE REFERENCIA RÁPIDA
# ═══════════════════════════════════════════════════════════════════════════

PARAMETROS = {
    'stock_minimo': STOCK_MINIMO_PELICULA,
    'mora_por_dia': MORA_POR_DIA_SOLES,
    'limite_pendientes': LIMITE_ALQUILERES_PENDIENTES,
    'dias_max_retraso': DIAS_MAXIMO_RETRASO,
    'prefijo_slug': PREFIJO_SLUG_OBLIGATORIO,
    'precio_minimo': PRECIO_MINIMO_ALQUILER,
}

# ═══════════════════════════════════════════════════════════════════════════
# VALIDACIONES Y REGLAS DE NEGOCIO
# ═══════════════════════════════════════════════════════════════════════════

"""
REGLAS DE VALIDACIÓN IMPLEMENTADAS:

1. STOCK MÍNIMO:
   - Validación: Pelicula.clean() → Valida stock >= STOCK_MINIMO_PELICULA
   - Validación: Alquiler.save() → No permite alquilar si stock < mínimo
   - Ubicación: tienda/models.py

2. MORA POR RETRASO:
   - Cálculo: Alquiler.calcular_mora() = días_retraso × MORA_POR_DIA_SOLES
   - Validación: Alquiler.clean() → Alerta si hay mora
   - Ubicación: tienda/models.py, tienda/advanced_views.py

3. LÍMITE DE ALQUILERES PENDIENTES:
   - Validación: Alquiler.save() → No permite si cliente tiene >= LIMITE_PENDIENTES sin pagar
   - Validación: AlquilerCreateForm.clean() → Alerta en formulario
   - Ubicación: tienda/models.py, tienda/forms.py

4. MÁXIMO DE DÍAS DE RETRASO:
   - Cálculo: Alquiler.get_dias_retraso() = hoy - fecha_alquiler - DIAS_MAXIMO_RETRASO
   - Validación: Alquiler.clean() → Valida que no exceda el máximo
   - Ubicación: tienda/models.py

5. PREFIJO DE SLUG OBLIGATORIO:
   - Validación: Pelicula.save() → Prefija automáticamente con PREFIJO_SLUG_OBLIGATORIO
   - Patrón: "{PREFIJO_SLUG_OBLIGATORIO}-{slug_generado}"
   - Ubicación: tienda/models.py

6. PRECIO MÍNIMO:
   - Validación: PeliculaForm.clean_precio_alquiler() → Debe ser >= PRECIO_MINIMO
   - Ubicación: tienda/forms.py
"""

# ═══════════════════════════════════════════════════════════════════════════
# MENSAJES DE ERROR PERSONALIZADOS
# ═══════════════════════════════════════════════════════════════════════════

MENSAJES_ERROR = {
    'stock_insuficiente': (
        f"Stock insuficiente. El stock mínimo requerido es {STOCK_MINIMO_PELICULA}."
    ),
    'limite_pendientes': (
        f"El cliente ha alcanzado el límite de alquileres pendientes ({LIMITE_ALQUILERES_PENDIENTES})."
    ),
    'exceso_retraso': (
        f"El alquiler ha excedido el tiempo máximo de retraso permitido ({DIAS_MAXIMO_RETRASO} días)."
    ),
    'precio_bajo': (
        f"El precio mínimo permitido es S/. {PRECIO_MINIMO_ALQUILER}."
    ),
}

# ═══════════════════════════════════════════════════════════════════════════
# EJEMPLOS DE USO
# ═══════════════════════════════════════════════════════════════════════════

"""
EJEMPLOS DE USO EN CÓDIGO:

1. Validar stock en vista:
   from .constants import STOCK_MINIMO_PELICULA
   if pelicula.stock < STOCK_MINIMO_PELICULA:
       # Error: stock insuficiente

2. Calcular mora:
   mora = alquiler.calcular_mora()  # Devuelve Decimal

3. Verificar alquileres pendientes:
   from tienda.models import Alquiler
   from .constants import LIMITE_ALQUILERES_PENDIENTES
   pendientes = Alquiler.objects.filter(cliente=cliente, pagado=False).count()
   if pendientes >= LIMITE_ALQUILERES_PENDIENTES:
       # Error: límite alcanzado

4. Obtener todos los parámetros:
   from .constants import PARAMETROS
   print(PARAMETROS['stock_minimo'])  # 4
"""
