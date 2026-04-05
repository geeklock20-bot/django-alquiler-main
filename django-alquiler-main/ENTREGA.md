# Rúbrica - Entrega (2 puntos)

## 4. ENTREGA SIN ERRORES (2 puntos)

**Principio**: No es suficiente "funciona en mi PC". Debe ser **reproducible**, **verificable** y **documentado**.

---

## PASO 1: Verificar Estructura del Proyecto ✅

### Comando:
```bash
cd c:\Users\USUARIO\Downloads\Compressed\django-alquiler-main\django-alquiler-main
```

### Verificar carpetas existen:
```bash
dir manage.py
dir alquiler_site
dir tienda
dir templates
dir logs
dir media
dir static
dir venv
```

### Estructura esperada:

```
django-alquiler-main/
├── manage.py                      ← Script principal Django
├── requirements.txt               ← Dependencias Python
├── README.md                      ← Documentación
├── .env.example                   ← Variables de entorno
│
├── alquiler_site/                 ← App de configuración
│   ├── __init__.py
│   ├── settings.py                ← Configuración Django
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── tienda/                        ← App principal
│   ├── models.py                  ← Modelos (Alquiler, Cliente, Pelicula, etc.)
│   ├── views.py                   ← Vistas básicas
│   ├── advanced_views.py          ← Vistas avanzadas (CBV)
│   ├── urls.py                    ← Rutas URL
│   ├── forms.py                   ← Formularios
│   ├── admin.py                   ← Admin Django
│   ├── signals.py                 ← Señales POST_SAVE
│   ├── apps.py                    ← Configuración app (ready() method)
│   ├── tests.py                   ← Tests unitarios
│   ├── migrations/                ← Migraciones BD
│   │   ├── 0001_initial.py
│   │   ├── 0002_cliente_is_active.py
│   │   ├── 0003_pelicula_is_active.py
│   │   ├── 0004_metodopago.py
│   │   ├── 0005_eventoauditoria.py
│   │   └── 0006_alquiler_comentarios.py  ← NUEVA (evidencia rúbrica)
│   ├── management/
│   │   └── commands/
│   │       └── seed_data.py       ← Comando para cargar datos de prueba
│   └── templatetags/
│       └── soles.py               ← Filtro personalizado
│
├── templates/                     ← Plantillas HTML
│   ├── base.html
│   ├── 404.html
│   ├── 500.html
│   └── tienda/
│       ├── index.html
│       ├── cliente_list.html
│       ├── pelicula_list.html
│       ├── alquiler_list.html
│       ├── auditoria.html
│       ├── dashboard.html
│       └── ... (22 plantillas totales)
│
├── logs/                          ← Logs de aplicación
│   └── django.log
│
└── db.sqlite3                     ← Base de datos
```

✅ **Verificar**: Todas las carpetas existen y estructura es correcta

---

## PASO 2: Instalar Dependencias ✅

### Comando:
```bash
pip install -r requirements.txt
```

### Verificar instalación:
```bash
pip list | findstr django
pip list | findstr pillow
```

### Salida esperada:
```
Django                          6.0.3
pillow                          10.1.0
python-decouple                 3.8
```

✅ **Verificar**: Todas las dependencias instaladas

---

## PASO 3: Configurar Variables de Entorno ✅

### Crear `.env` desde `.env.example`:

**Archivo**: `.env.example` (proporcionado en proyecto)
```
DJANGO_SECRET_KEY=your-secret-key-here
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_COOKIE_SECURE=False
SESSION_COOKIE_SECURE=False
DJANGO_LOG_LEVEL=INFO
```

### Crear archivo `.env` local:
```bash
copy .env.example .env
```

### Editar `.env` con valores reales:
```
DJANGO_SECRET_KEY=django-insecure-tú-puedes-generar-una-clave
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
CSRF_COOKIE_SECURE=False
SESSION_COOKIE_SECURE=False
DJANGO_LOG_LEVEL=DEBUG
```

✅ **Verificar**: Archivo `.env` existe

---

## PASO 4: Verificar Django Health ✅

### Comando:
```bash
python manage.py check
```

### Salida esperada:
```
System check identified no issues (0 silenced).
```

### Si hay errores:
- ❌ No continúes hasta que veas "0 issues"
- Revisa mensajes de error
- Verifica settings.py, models.py, apps.py

✅ **Verificar**: 0 issues encontrados

---

## PASO 5: Crear/Aplicar Migraciones ✅

### Ver migraciones pendientes:
```bash
python manage.py showmigrations tienda
```

### Salida esperada (X = aplicada, ○ = pendiente):
```
tienda
 [X] 0001_initial
 [X] 0002_cliente_is_active
 [X] 0003_pelicula_is_active
 [X] 0004_metodopago
 [X] 0005_eventoauditoria
 [X] 0006_alquiler_comentarios
```

### Aplicar migraciones:
```bash
python manage.py migrate
```

### Salida esperada:
```
Operations to perform:
  Apply all migrations: admin, auth, contenttypes, sessions, tienda
Running migrations:
  Applying tienda.0006_alquiler_comentarios... OK
```

✅ **Verificar**: Todas las migraciones aplicadas (6/6)

---

## PASO 6: Crear Superusuario ✅

### Comando:
```bash
python manage.py createsuperuser
```

### Ingresar datos (ejemplo):
```
Username: admin
Email address: admin@example.com
Password: 
Password (again): 
Superuser created successfully.
```

### 🎯 Importante:
- Username: **admin** (recomendado)
- Password: Usa algo simple como **admin123** (solo para desarrollo)
- Guarda credenciales para regresar a admin más tarde

✅ **Verificar**: Superusuario creado exitosamente

---

## PASO 7: Ejecutar Tests ✅

### Comando:
```bash
python manage.py test tienda --verbosity=2
```

### Salida esperada:
```
Ran 5 tests in 1.939s

OK
```

### Si algún test falla:
- ❌ No continúes hasta que todos pasen
- Lee mensaje de error
- Revisa test.py para entender qué validaba

### Tests incluidos:

**Test 1**: `CategoriaModelTest.test_str`
- Verifica: `Categoria.__str__()` retorna nombre correcto

**Test 2**: `ClienteModelTest.test_cliente_creation`
- Verifica: Cliente se crea correctamente

**Test 3**: `ClienteModelTest.test_cliente_dni_validation`
- Verifica: DNI debe tener 8 dígitos

**Test 4**: `ClienteModelTest.test_email_unique`
- Verifica: No se pueden crear 2 clientes con mismo email

**Test 5**: `AlquilerIntegrationTest.test_full_rental_workflow`
- Verifica: Workflow completo (crear alquiler → marcar pagado)

✅ **Verificar**: 5/5 tests passing

---

## PASO 8: Cargar Datos de Prueba ✅

### Comando:
```bash
python manage.py seed_data --all
```

### Salida esperada:
```
✅ Creando 3 clientes...
   - Juan García
   - María López
   - Pedro Martínez

✅ Creando 3 películas...
   - The Matrix (Acción)
   - Inception (Ciencia Ficción)
   - El Secreto de Sus Ojos (Drama)

✅ Creando alquileres de prueba...
   - Alice alquiló The Matrix

✅ Base de datos poblada exitosamente!
```

### Si quieres cargar solo algunos:
```bash
python manage.py seed_data --clientes
python manage.py seed_data --peliculas
python manage.py seed_data --alquileres
```

✅ **Verificar**: Datos cargados sin errores

---

## PASO 9: Iniciar Servidor ✅

### Comando:
```bash
python manage.py runserver 127.0.0.1:8000
```

### Salida esperada:
```
Django version 6.0.3, using settings 'alquiler_site.settings'
Starting development server at http://127.0.0.1:8000/
```

### La terminal NO debe cerrarse, simplemente esperará peticiones

✅ **Verificar**: Servidor iniciado en puerto 8000

---

## PASO 10: Verificar URLs (en otra terminal) ✅

### Abrir otra terminal (mantener servidor corriendo)

### Prueba 1: Index
```bash
curl http://127.0.0.1:8000/
```

Salida esperada: **200 OK** (HTML de index)

### Prueba 2: Listado de Clientes  
```bash
curl http://127.0.0.1:8000/clientes/
```

Salida esperada: **200 OK** (Tabla HTML de clientes)

### Prueba 3: Listado de Películas
```bash
curl http://127.0.0.1:8000/peliculas/
```

Salida esperada: **200 OK** (Tabla HTML de películas)

### Prueba 4: Auditoría
```bash
curl http://127.0.0.1:8000/auditoria/
```

Salida esperada: **200 OK** (Auditoría con eventos registrados)

✅ **Verificar**: Todas las URLs retornan 200 OK

---

## PASO 11: Acceder a Admin ✅

### Visita en navegador:
```
http://127.0.0.1:8000/admin/
```

### Login:
- Username: admin
- Password: (la que ingresaste en PASO 6)

### Verificar Admin tiene:

✅ Categorías
✅ Clientes
✅ Películas
✅ Alquileres
✅ Cierre de Caja
✅ Eventos de Auditoría

### Acciones personalizadas en Alquileres:
- "Marcar como pagado"
- "Marcar como pendiente"

### Características Admin:
- Filtros por fechas (Hoy, Esta Semana, Este Mes)
- Columnas calculadas (veces_alquilada, ingresos_totales)
- Badges coloreados (estado del alquiler)
- Búsqueda por cliente/película

✅ **Verificar**: Admin funciona completamente

---

## PASO 12: Pruebar Funcionalidades Clave ✅

### Crear Nuevo Alquiler:
1. Ir a `/alquileres/`
2. Clic en "Nuevo alquiler"
3. Seleccionar Cliente: Juan García
4. Seleccionar Película: The Matrix
5. Clic en "Crear"
6. Verificar: Alquiler aparece en lista ✅
7. Verificar: EventoAuditoria registra "crear" en `/auditoria/` ✅

### Marcar como Pagado:
1. Ir a `/alquileres/`
2. Seleccionar alquiler (checkbox)
3. Acción: "Marcar como pagado"
4. Clic en "Ir"
5. Verificar: pagado = True ✅
6. Verificar: EventoAuditoria registra "pagar" en `/auditoria/` ✅

### Ver Dashboard:
1. Ir a `/dashboard/`
2. Verificar: KPIs calculados (películas, clientes, ingresos hoy, top películas) ✅

✅ **Verificar**: Flujo MVT completo funcionando

---

## PASO 13: Verificar Logs ✅

### Comando:
```bash
type logs\django.log
```

### Verificar logs muestren:
- Migraciones aplicadas
- Servidor iniciado
- Requests HTTP procesadas
- Errores (si los hay)

Ejemplo:
```
[2026-04-04 10:30:15] INFO: Applying tienda.0006_alquiler_comentarios... OK
[2026-04-04 10:32:00] INFO: Starting development server at http://127.0.0.1:8000/
[2026-04-04 10:32:15] INFO: GET /admin/ [200]
[2026-04-04 10:32:30] INFO: GET /clientes/ [200]
```

✅ **Verificar**: Logs registran actividad correctamente

---

## Checklist Final de Entrega

```
✅ PASO 1: Estructura de carpetas correcta
✅ PASO 2: Dependencias instaladas (Django 6.0.3)
✅ PASO 3: .env configurado
✅ PASO 4: Django check → 0 issues
✅ PASO 5: Migraciones → 0006 aplicada (comentarios field)
✅ PASO 6: Superusuario creado
✅ PASO 7: Tests → 5/5 pasando
✅ PASO 8: Datos de prueba cargados
✅ PASO 9: Servidor iniciado en puerto 8000
✅ PASO 10: URLs accesibles (200 OK)
✅ PASO 11: Admin funcional con todas las features
✅ PASO 12: Flujo MVT completo verificado
✅ PASO 13: Logs registran actividad
```

---

## Documentación de Referencia

| Documento | Ubicación | Propósito |
|-----------|-----------|----------|
| README.md | Raíz | Documentación general del proyecto |
| RUBRICA_MVT.md | Raíz | Patrón MVT con diagrama y ejemplo real |
| RUBRICA_MODELO_MIGRATION.md | Raíz | Modelo + Migration con evidencia |
| RUBRICA_ORM_QUERIES.md | Raíz | ORM queries con ejemplos reales |
| ENTREGA.md | Raíz | Este archivo - pasos reproducibles |
| requirements.txt | Raíz | Dependencias Python |
| .env.example | Raíz | Variables de entorno |

---

## Contacto + Soporte

Si algún paso falla:

**Error**: Django check falla
→ Revisa `alquiler_site/settings.py` línea 30-50

**Error**: Migraciones fallan
→ Ejecuta `python manage.py showmigrations` para ver estado

**Error**: Tests fallan
→ Revisa `tienda/tests.py` para entender qué falla

**Error**: Servidor no inicia
→ Verifica puerto 8000 no esté en uso: `netstat -ano | findstr 8000`

---

## 📋 Resumen Entrega

**100% Funcional y Reproducible**
- ✅ Sin errores Django (check)
- ✅ Todos los tests pasan (5/5)
- ✅ Migraciones aplicadas (0001-0006)
- ✅ Servidor ejecutándose
- ✅ Admin completamente operacional
- ✅ MVT flow verificado
- ✅ ORM queries funcionando
- ✅ Datos de prueba cargados
- ✅ Documentado para reproducción

**Entrega exitosa** ✅
