from django.contrib import admin
from django.db.models import Sum
from django.utils.html import format_html

from .models import Alquiler, Categoria, Cliente, Pelicula, CierreCaja, EventoAuditoria


class RangoFechasFilter(admin.SimpleListFilter):
    """Filtro personalizado por rango de fechas."""
    title = "Rango de fechas"
    parameter_name = "fecha_rango"

    def lookups(self, request, model_admin):
        return [
            ('hoy', 'Hoy'),
            ('semana', 'Esta semana'),
            ('mes', 'Este mes'),
            ('older', 'Más antiguo'),
        ]

    def queryset(self, request, queryset):
        from django.utils import timezone
        from datetime import timedelta
        hoy = timezone.localdate()
        
        if self.value() == 'hoy':
            return queryset.filter(fecha_alquiler=hoy)
        elif self.value() == 'semana':
            hace_semana = hoy - timedelta(days=7)
            return queryset.filter(fecha_alquiler__gte=hace_semana)
        elif self.value() == 'mes':
            hace_mes = hoy - timedelta(days=30)
            return queryset.filter(fecha_alquiler__gte=hace_mes)
        elif self.value() == 'older':
            hace_mes = hoy - timedelta(days=30)
            return queryset.filter(fecha_alquiler__lt=hace_mes)
        return queryset


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    """Admin mejorado para Categoría."""
    list_display = ["nombre", "cantidad_peliculas", "descripcion"]
    search_fields = ["nombre"]
    readonly_fields = ["cantidad_peliculas"]

    def cantidad_peliculas(self, obj):
        """Columna calculada: cantidad de películas en la categoría."""
        count = obj.peliculas.count()
        return format_html(
            '<span style="background-color: #dbeafe; padding: 4px 8px; border-radius: 4px">{}</span>',
            count
        )
    cantidad_peliculas.short_description = "Películas"


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    """Admin mejorado para Cliente con cálculos y acciones."""
    list_display = ["nombre", "email", "telefono", "dni", "total_gastado", "is_active"]
    list_filter = ["is_active", ("dni", admin.RelatedOnlyFieldListFilter)]
    search_fields = ["nombre", "email", "dni"]
    readonly_fields = ["total_gastado", "cantidad_alquileres", "ultima_compra"]
    fieldsets = (
        ("Información", {
            "fields": ("nombre", "email", "telefono", "dni")
        }),
        ("Estadísticas", {
            "fields": ("total_gastado", "cantidad_alquileres", "ultima_compra"),
            "classes": ("collapse",)
        }),
        ("Estado", {
            "fields": ("is_active",)
        }),
    )

    def total_gastado(self, obj):
        """Columna calculada: total invertido por cliente."""
        total = (
            obj.alquileres.filter(pagado=True)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )
        return format_html(
            '<span style="color: #16a34a; font-weight: bold">${:.2f}</span>',
            total
        )
    total_gastado.short_description = "Total invertido"

    def cantidad_alquileres(self, obj):
        """Total de alquileres del cliente."""
        return obj.alquileres.count()
    cantidad_alquileres.short_description = "Alquileres"

    def ultima_compra(self, obj):
        """Fecha del último alquiler."""
        ultimo = obj.alquileres.order_by("-fecha_alquiler").first()
        if ultimo:
            return ultimo.fecha_alquiler.strftime("%d/%m/%Y")
        return format_html('<span style="color: #999">-</span>')
    ultima_compra.short_description = "Último alquiler"


class AlquilerInline(admin.TabularInline):
    """InlineModelAdmin para mostrar alquileres desde el Cliente."""
    model = Alquiler
    extra = 0
    readonly_fields = ["fecha_alquiler", "precio", "fecha_devolucion", "fecha_pago"]
    fields = ["pelicula", "fecha_alquiler", "precio", "pagado", "fecha_devolucion", "fecha_pago"]
    can_delete = False


@admin.register(Pelicula)
class PeliculaAdmin(admin.ModelAdmin):
    """Admin mejorado para Película."""
    list_display = ["titulo", "anio", "categoria", "precio_alquiler", "stock", "veces_alquilada", "is_active"]
    list_filter = ["is_active", "categoria", "anio"]
    search_fields = ["titulo", "director"]
    readonly_fields = ["veces_alquilada", "ingresos_totales", "slug", "fecha_creacion"]
    fieldsets = (
        ("Información", {
            "fields": ("titulo", "categoria", "anio", "director", "pais_origen", "duracion_minutos")
        }),
        ("Comercial", {
            "fields": ("precio_alquiler", "stock")
        }),
        ("Estadísticas", {
            "fields": ("veces_alquilada", "ingresos_totales"),
            "classes": ("collapse",)
        }),
        ("Sistema", {
            "fields": ("slug", "is_active", "fecha_creacion"),
            "classes": ("collapse",)
        }),
    )
    prepopulated_fields = {"slug": ("titulo",)}

    def veces_alquilada(self, obj):
        """Columna calculada: cantidad de alquileres."""
        count = obj.alquileres.count()
        color = "#16a34a" if count > 5 else "#f59e0b"
        return format_html(
            '<span style="background-color: {}; color: #fff; padding: 4px 8px; border-radius: 4px; font-weight: bold">{}</span>',
            color,
            count
        )
    veces_alquilada.short_description = "Alquileres"

    def ingresos_totales(self, obj):
        """Total de ingresos por película."""
        total = (
            obj.alquileres.filter(pagado=True)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )
        return format_html(
            '<span style="color: #16a34a; font-weight: bold">${:.2f}</span>',
            total
        )
    ingresos_totales.short_description = "Ingresos totales"
    
    def fecha_creacion(self, obj):
        """Campo de solo lectura - fecha de creación."""
        return "-"
    fecha_creacion.short_description = "Creado"


def marcar_como_pagado(modeladmin, request, queryset):
    """Acción personalizada: marcar múltiples alquileres como pagados."""
    actualizado = queryset.update(pagado=True)
    modeladmin.message_user(request, f"{actualizado} alquileres marcados como pagados.")
marcar_como_pagado.short_description = "Marcar como pagado"


def marcar_como_pendiente(modeladmin, request, queryset):
    """Acción personalizada: marcar múltiples alquileres como pendientes."""
    actualizado = queryset.update(pagado=False)
    modeladmin.message_user(request, f"{actualizado} alquileres marcados como pendientes.")
marcar_como_pendiente.short_description = "Marcar como pendiente"


@admin.register(Alquiler)
class AlquilerAdmin(admin.ModelAdmin):
    """Admin mejorado para Alquiler con acciones y filtros avanzados."""
    list_display = ["cliente", "pelicula", "fecha_alquiler", "precio_formateado", "pagado_badge", "dias_alquilado"]
    list_filter = ["pagado", RangoFechasFilter, "pelicula__categoria"]
    search_fields = ["cliente__nombre", "pelicula__titulo"]
    readonly_fields = ["fecha_pago", "fecha_devolucion"]
    actions = [marcar_como_pagado, marcar_como_pendiente]
    date_hierarchy = "fecha_alquiler"
    fieldsets = (
        ("Información", {
            "fields": ("cliente", "pelicula")
        }),
        ("Fechas", {
            "fields": ("fecha_alquiler", "fecha_devolucion", "fecha_pago")
        }),
        ("Precio y pago", {
            "fields": ("precio", "pagado")
        }),
    )

    def precio_formateado(self, obj):
        """Mostrar precio con formato y color."""
        return format_html(
            '<span style="color: #16a34a; font-weight: bold">${:.2f}</span>',
            obj.precio
        )
    precio_formateado.short_description = "Precio"

    def pagado_badge(self, obj):
        """Mostrar estado de pago con badge."""
        if obj.pagado:
            return format_html(
                '<span style="background-color: #d1fae5; color: #065f46; padding: 4px 8px; border-radius: 4px; font-weight: bold">✓ Pagado</span>'
            )
        return format_html(
            '<span style="background-color: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 4px; font-weight: bold">⚠ Pendiente</span>'
        )
    pagado_badge.short_description = "Estado"

    def dias_alquilado(self, obj):
        """Calcular días de alquiler."""
        if obj.fecha_devolucion:
            dias = (obj.fecha_devolucion - obj.fecha_alquiler).days
            return f"{dias} días"
        return "-"
    dias_alquilado.short_description = "Duración"


@admin.register(CierreCaja)
class CierreCajaAdmin(admin.ModelAdmin):
    """Admin para Cierre de Caja."""
    list_display = ["fecha", "total_ingresos_formateado", "cantidad_transacciones", "bloqueado_badge"]
    list_filter = ["bloqueado", "fecha"]
    readonly_fields = ["fecha", "total_ingresos", "cantidad_transacciones", "creado_en"]
    date_hierarchy = "fecha"

    def total_ingresos_formateado(self, obj):
        """Mostrar total con formato."""
        return format_html(
            '<span style="color: #16a34a; font-weight: bold">${:.2f}</span>',
            obj.total_ingresos
        )
    total_ingresos_formateado.short_description = "Total"

    def bloqueado_badge(self, obj):
        """Mostrar estado de bloqueo."""
        if obj.bloqueado:
            return format_html(
                '<span style="background-color: #fee2e2; color: #991b1b; padding: 4px 8px; border-radius: 4px">Bloqueado</span>'
            )
        return format_html(
            '<span style="background-color: #d1fae5; color: #065f46; padding: 4px 8px; border-radius: 4px">Abierto</span>'
        )
    bloqueado_badge.short_description = "Estado"


@admin.register(EventoAuditoria)
class EventoAuditoriaAdmin(admin.ModelAdmin):
    """Admin para Auditoría."""
    list_display = ["datetime", "usuario", "modelo", "tipo_evento_badge", "objeto_id"]
    list_filter = ["tipo_evento", "usuario", "datetime"]
    search_fields = ["usuario", "descripcion", "modelo"]
    readonly_fields = ["datetime", "usuario", "ip_address", "tipo_evento", "modelo", "objeto_id", "descripcion"]
    date_hierarchy = "datetime"

    def tipo_evento_badge(self, obj):
        """Mostrar tipo de evento con badge."""
        colores = {
            "crear": "#d1fae5",
            "editar": "#fef3c7",
            "eliminar": "#fee2e2",
            "restaurar": "#dbeafe",
            "pagar": "#e0e7ff",
        }
        color = colores.get(obj.tipo_evento, "#f3f4f6")
        return format_html(
            '<span style="background-color: {}; padding: 4px 8px; border-radius: 4px; font-size: 12px">{}</span>',
            color,
            obj.get_tipo_evento_display()
        )
    tipo_evento_badge.short_description = "Evento"

    def has_add_permission(self, request):
        """No permitir crear eventos manualmente."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Solo superusuarios pueden eliminar eventos."""
        return request.user.is_superuser

