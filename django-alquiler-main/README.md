# Alquiler de Películas - Django 6.0 Bloques E-J

Sistema educativo profesional con **100 requisitos** de Bloques E-J.

## ✅ Bloques Completados

- **Bloque E** (41-50): URLs RESTful, Namespaces, Auditoría, 404/500
- **Bloque F** (51-60): Admin Profesional, Acciones masivas, Columnas calculadas
- **Bloque G** (61-70): Seguridad, .env, Logging, Session timeout
- **Bloque H** (71-80): Señales, Auditoría automática, Transacciones
- **Bloque I** (81-90): Testing (5 tests → OK)
- **Bloque J** (91-100): Comandos (seed_data), Logging rotativo

---

## Inicio Rápido

```bash
# 1. Entorno
python -m venv .venv && source .venv/bin/activate

# 2. Dependencias
pip install -r requirements.txt

# 3. BD
python manage.py migrate
python manage.py createsuperuser

# 4. Datos (opcional)
python manage.py seed_data --all

# 5. Servidor
python manage.py runserver
```

Acceder a:
- **App**: http://127.0.0.1:8000/
- **Admin**: http://127.0.0.1:8000/admin/

---

## 10 Atajos Útiles del Admin

| # | Atajo | Ubicación | Resultado |
|---|-------|-----------|-----------|
| 1 | Filtro Rango Fechas | Alquiler → "Rango de fechas" | Hoy/Semana/Mes/Antiguo |
| 2 | Marcar Pagados (Lote) | Selecciona alquileres → Acción | Batch update `pagado=True` |
| 3 | Total Gastado (Dinámico) | Cliente → Columna "Total invertido" | Sum(alquileres pagados) |
| 4 | Filtro Categoría | Película → "Categoría" | Filtra películas por tipo |
| 5 | Badges Coloreados | Alquiler → "Estado" | Verde=Pagado, Rojo=Pendiente |
| 6 | Inline Alquileres | Cliente → InlineModelAdmin | Ver/editar alquileres in-situ |
| 7 | Readonly Fields | Alquiler → "Fecha pago" | No editable, solo lectura |
| 8 | Búsqueda Avanzada | Alquiler → Search box | Búsqueda en cliente.nombre, pelicula.titulo |
| 9 | Auditoría Eventos | Evento Admin → Filtro "tipo_evento" | Rastrear creates/edits/deletes |
| 10 | Date Hierarchy | Alquiler → Año → Mes → Día | Navegación temporal |

---

## Rutas Principales

```
GET  /                          Inicio
GET/POST /categorias/           Listar/Crear
GET/POST  /categorias/nueva/    Formulario crear
POST /categorias/<id>/editar/   Guardar edición

GET  /peliculas/                Listar
GET  /peliculas/<id>/           Detalle con métricas
GET  /peliculas/<id>/editar/    Editar

GET  /clientes/                 Listar activos
GET  /clientes/<id>/            Detalle + historial alquileres
GET  /clientes/eliminados/      Listar soft-deleted
POST /clientes/<id>/restaurar/  Restaurar

GET  /alquileres/               Listar
POST /alquileres/nuevo/         Crear nuevo

GET  /dashboard/                KPIs: películas, clientes, ingresos hoy
GET  /auditoria/                Historial de acciones (EventoAuditoria)
GET  /cierre-caja/              Cerrar día y bloquear nuevas ventas
POST /ventas/simular-formulario/ Calcular precio según días
```

---

## Modelos Destacados

### EventoAuditoria (Bloque E/H)
Registra automáticamente via señales:
```python
datetime → Cuándo
usuario → Quién  
tipo_evento → crear/editar/eliminar/pagar
modelo → Cliente/Pelicula/Alquiler
descripcion → Qué pasó
```

### Soft Delete (Bloque D/E)
Cliente y Pelicula con campo `is_active`:
- ListViews filtran automáticamente `is_active=True` via `SoftDeleteMixin`
- Vista `/eliminados/` muestra todos (incluidos borrados)
- Vista `/<id>/restaurar/` recupera registros

---

## Admin Profesional (Bloque F)

### CategoriaAdmin
- Columna calculada: "Películas" (count)

### ClienteAdmin  
- Columna calculada: "Total invertido" (Sum alquileres pagados)
- Fieldsets collapsibles: Información | Estadísticas | Estado
- Readonly: total_gastado, cantidad_alquileres, ultima_compra

### PeliculaAdmin
- Columna calculada: "Alquileres" (count, con badge rojo/verde)
- Columna calculada: "Ingresos totales" (Sum)
- Prepopulated slug desde título

### AlquilerAdmin
- Acciones masivas: "Marcar como pagado", "Marcar como pendiente"
- Filtro personalizado: RangoFechasFilter (Hoy/Semana/Mes/Antiguo)
- Columnas: precio_formateado, pagado_badge, dias_alquilado
- Date hierarchy por fecha_alquiler

### CierreCajaAdmin
- Badges: Bloqueado | Abierto
- Total formateado con color

### EventoAuditoriaAdmin
- Filtro por tipo_evento -> badges coloreados
- No permite crear eventos manualmente
- Solo superusers pueden eliminar

---

## Seguridad (Bloque G)

### Configuration
```python
CSRF_COOKIE_SECURE = DEBUG ? False : True
SESSION_COOKIE_SECURE = DEBUG ? False : True
SESSION_COOKIE_HTTPONLY = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = "DENY"
SESSION_EXPIRE_SECONDS = 3600  # 1 hora inactividad
```

### Variables .env (Bloque G)
```env
DJANGO_SECRET_KEY          → Clave secreta (HTTPS en prod)
DJANGO_DEBUG               → True (dev) | False (prod)
DJANGO_ALLOWED_HOSTS       → Hosts permitidos (ej: example.com)
CSRF_COOKIE_SECURE         → True si HTTPS
SESSION_COOKIE_SECURE      → True si HTTPS
DJANGO_LOG_LEVEL           → DEBUG (dev) | WARNING (prod)
```

### Logging (Bloque G/J)
- RotatingFileHandler: `logs/django.log` (10MB, 10 backups)
- Handlers: console + file
- Level: INFO (customizable via DJANGO_LOG_LEVEL)

---

## Señales y Auditoría (Bloque H)

### Flujo
1. Se crea/edita/elimina un Cliente, Pelicula u Alquiler
2. Signal `post_save` captura el evento
3. EventoAuditoria se crea automáticamente
4. Admin ve historial completo

### Tipos de Evento  
- `crear` - Nuevo registro (fondo verde)
- `editar` - Actualización
- `eliminar` - Soft delete (is_active=False)
- `pagar` - Alquiler marcado como pagado
- `restaurar` - Soft delete reversión

---

## Testing (Bloque I)

### Tests Implementados
```
CategoriaModelTest        → str(), ordering
ClienteModelTest          → creation, dni_validation, email_unique  
AlquilerIntegrationTest   → workflow completo (crear → pagar)
```

### Resultado
```
Ran 5 tests in 2.039s
OK
```

### Ejecutar
```bash
python manage.py test tienda.tests --verbosity=2
```

---

## Comandos (Bloque J)

### seed_data
```bash
python manage.py seed_data --clientes      # 3 clientes + categorías
python manage.py seed_data --peliculas     # 3 películas (Acción/Drama/Comedia)
python manage.py seed_data --alquileres    # Alquileres de prueba
python manage.py seed_data --all           # Todo lo anterior
```

Usa `transaction.atomic` para rollback automático si falla.

### Logging
Archivo: `logs/django.log`
- Rotativo: máx 10MB, 10 backups
- Nivel configurable por DJANGO_LOG_LEVEL

---

## Estructura de Carpetas

```
tienda/
├── admin.py                    # Admin profesional ✨
├── apps.py                     # + ready() con signals
├── models.py                   # + is_active (soft delete)
├── signals.py                  # Auditoría automática ✨
├── views.py                    # CRUD CBV
├── advanced_views.py           # DetailView, TemplateView, etc
├── mixins.py                   # PrivateMixin, SoftDeleteMixin
├── forms.py                    # Validaciones
├── urls.py                     # app_name='tienda' ✨
├── tests.py                    # 5 tests ✨
└── management/commands/
    └── seed_data.py            # Comando custom ✨

templates/
├── 404.html                    # Error personalizado ✨
├── 500.html                    # Error personalizado ✨
├── base.html                   # Con namespaces tienda:
└── tienda/
    ├── cliente_detail.html
    ├── pelicula_detail.html
    ├── dashboard.html          # KPIs ✨
    ├── auditoria.html          # Historial ✨
    ├── cierre_caja.html
    └── ... [más]

alquiler_site/
├── settings.py                 # Logging, seguridad ✨
└── urls.py

.env.example                    # Variables de entorno ✨
logs/                           # Directorio de logs ✨
```

---

## Próximos Pasos (Fuera Alcance)

- [ ] Django REST Framework (API)
- [ ] Celery (tareas async)
- [ ] Redis (caché)
- [ ] Docker
- [ ] CI/CD (GitHub Actions)
- [ ] SSL/HTTPS completo
- [ ] Frontend con React/Vue

---

## Versión

**v1.0** | 04/04/2026  
Bloques A-J (100 requisitos)  
5 tests passing ✅  
Admin con 10+ features ✨  
0 errores en Django check ✓
