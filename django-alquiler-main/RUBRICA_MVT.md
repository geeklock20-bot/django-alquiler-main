# Rúbrica de Entrega - Alquiler de Películas

## 1. MVT Y FLUJO (3 puntos)

### Patrón MVT en Django

**MVT = Modelos → Vistas → Plantillas**

El flujo de una petición HTTP en este proyecto:

```
1. USUARIO hace clic en "Nuevo alquiler"
   ↓
2. URL ROUTING (urls.py) reconoce la ruta
   /alquileres/nuevo/ → views.AlquilerCreateView
   ↓
3. VISTA (views.py) procesa la lógica
   - GET: renderiza formulario
   - POST: valida y guarda en BD
   ↓
4. MODELO (models.py) se guarda en BD
   - Valida restricciones
   - Crea registro Alquiler
   ↓
5. PLANTILLA (HTML) renderiza el resultado
   - Muestra lista actualizada
```

---

### Ejemplo Real del Proyecto: Crear un Alquiler

**Usuario hace clic** en `/alquileres/nuevo/`

#### PASO 1: URL ROUTING (`tienda/urls.py`)
```python
path("alquileres/nuevo/", views.AlquilerCreateView.as_view(), name="alquiler_create"),
```
→ Cuando usuario accede a `/alquileres/nuevo/`, Django busca esta ruta y ejecuta `AlquilerCreateView`

#### PASO 2: VISTA (`tienda/views.py`)
```python
class AlquilerCreateView(CreateView):
    model = Alquiler
    form_class = AlquilerCreateForm
    template_name = 'tienda/alquiler_form.html'
    success_url = reverse_lazy('tienda:alquiler_list')
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['titulo'] = 'Nuevo alquiler'
        return ctx
```
→ La vista crea un formulario vacío (GET) o procesa el envío (POST)

#### PASO 3: FORMULARIO + VALIDACIÓN (`tienda/forms.py`)
```python
class AlquilerCreateForm(forms.ModelForm):
    class Meta:
        model = Alquiler
        fields = ['cliente', 'pelicula']
    
    def clean(self):
        pelicula = self.cleaned_data.get('pelicula')
        if pelicula and pelicula.stock <= 0:
            raise ValidationError("Esta película no tiene stock disponible")
        return self.cleaned_data
```
→ Valida que haya stock disponible

#### PASO 4: MODELO (`tienda/models.py`)
```python
class Alquiler(models.Model):
    cliente = ForeignKey(Cliente, on_delete=models.CASCADE)
    pelicula = ForeignKey(Pelicula, on_delete=models.PROTECT)
    fecha_alquiler = DateField(default=timezone.localdate)
    precio = DecimalField(...)
    pagado = BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        # Valida que stock sea > 0
        if self.pelicula.stock <= 0:
            raise ValueError("No hay stock")
        # Asigna precio automático
        if self.precio is None:
            self.precio = self.pelicula.precio_alquiler
        super().save(*args, **kwargs)
```
→ Django guarda el registro en la tabla `tienda_alquiler` en la BD

#### PASO 5: PLANTILLA (`templates/tienda/alquiler_form.html`)
```html
{% extends "base.html" %}

{% block content %}
    <h2>{{ titulo }}</h2>
    <form method="post">
        {% csrf_token %}
        <label>Cliente: {{ form.cliente }}</label>
        <label>Película: {{ form.pelicula }}</label>
        <button type="submit">Crear alquiler</button>
    </form>
{% endblock %}
```
→ Renderiza formulario HTML interactivo

#### PASO 6: REDIRECCIÓN (success_url)
```python
success_url = reverse_lazy('tienda:alquiler_list')
```
→ POST exitoso redirige a `/alquileres/` (list view)

#### PASO 7: LISTADO y AUDITORÍA
- ListView muestra todos los alquileres
- Señal `post_save` crea automáticamente un `EventoAuditoria`
- Admin ve el registro en la tabla de auditoría

---

### Diagrama Completo

```
┌─────────────────────────────────────────────────────┐
│ 1. USUARIO clic en "Nuevo alquiler"                 │
│    URL: /alquileres/nuevo/                          │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 2. URLs.py ROUTING                                   │
│    path("alquileres/nuevo/", AlquilerCreateView) →  │
│    BUSCA: views.AlquilerCreateView.as_view()        │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 3. VISTA (Create) - GET                             │
│    AlquilerCreateView.get()                          │
│    - Crea formulario vacío                           │
│    - context['form'] = AlquilerCreateForm()          │
│    - Renderiza template                              │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 4. PLANTILLA Renderizada                             │
│    alquiler_form.html                                │
│    Usuario ve formulario con campos cliente/película │
│    Usuario llena datos y clickea "Crear"             │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 5. VISTA (Create) - POST                            │
│    AlquilerCreateView.post()                         │
│    - form_class validate (AlquilerCreateForm)        │
│    - Ejecuta clean() → verifica stock > 0            │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 6. MODELO - save()                                   │
│    alquiler.save()                                   │
│    - Valida restricciones                            │
│    - Asigna precio automático                        │
│    - Ejecuta queryset: INSERT INTO tienda_alquiler   │
│    - BD graba registro                               │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 7. SEÑAL post_save                                   │
│    signals.py → registrar_cambio_alquiler()          │
│    - Crea EventoAuditoria(tipo='crear')              │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 8. REDIRECCIÓN                                       │
│    success_url = '/alquileres/'                      │
│    → HttpRedirectResponse(status=302)                │
└──────────────────────┬────────────────────────────────┘
                       ↓
┌─────────────────────────────────────────────────────┐
│ 9. NUEVA PETICIÓN: GET /alquileres/                 │
│    → AlquilerListView renderiza lista actualizada    │
│    Usuario ve su nuevo alquiler en la tabla          │
│    ✓ CICLO COMPLETO                                 │
└─────────────────────────────────────────────────────┘
```

---

## Resumen MVT

| Componente | Función | En nuestro ejemplo |
|-----------|---------|-------------------|
| **URL** | Enruta petición a vista | `/alquileres/nuevo/` → AlquilerCreateView |
| **VISTA** | Procesa lógica | GET=formulario, POST=guardar |
| **MODELO** | Valida y guarda datos | Alquiler.save() con restricciones |
| **PLANTILLA** | Renderiza HTML | alquiler_form.html con formulario |
| **SEÑAL** | Auditoría automática | EventoAuditoria se crea post_save |

✅ **Ciclo MVT completo y funcional en producción**
