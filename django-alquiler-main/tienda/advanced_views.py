"""Vistas avanzadas para Bloque D — Vistas basadas en clases y mixins."""

from decimal import Decimal
from django.db.models import Count, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import DetailView, FormView, ListView, TemplateView, UpdateView, View

from .forms import SimularVentasForm
from .mixins import PrivateMixin, PaginationOrderingMixin, SoftDeleteMixin
from .models import Alquiler, Cliente, Pelicula, CierreCaja, EventoAuditoria


class ClienteDetailView(DetailView, PrivateMixin):
    """DetailView de cliente con historial de alquileres."""

    model = Cliente
    template_name = "tienda/cliente_detail.html"
    context_object_name = "cliente"

    def get_context_data(self, **kwargs):
        from django.conf import settings
        
        ctx = super().get_context_data(**kwargs)
        cliente = self.get_object()
        alquileres = Alquiler.objects.filter(cliente=cliente).select_related(
            "pelicula", "pelicula__categoria"
        ).order_by("-fecha_alquiler")
        
        ctx["alquileres"] = alquileres
        ctx["total_gastado"] = (
            Alquiler.objects.filter(cliente=cliente, pagado=True)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )
        ctx["alquileres_pendientes"] = Alquiler.objects.filter(cliente=cliente, pagado=False).count()
        
        # Información de parámetros de negocio y mora
        alquileres_con_mora = []
        mora_total = Decimal('0.00')
        
        for alquiler in alquileres.filter(pagado=False):
            mora = alquiler.calcular_mora()
            if mora > 0:
                alquileres_con_mora.append({
                    "alquiler": alquiler,
                    "mora": mora,
                    "dias_retraso": alquiler.get_dias_retraso()
                })
                mora_total += mora
        
        ctx["alquileres_con_mora"] = alquileres_con_mora
        ctx["mora_total"] = mora_total
        ctx["parametros_negocio"] = {
            "limite_pendientes": settings.LIMITE_ALQUILERES_PENDIENTES,
            "dias_max_retraso": settings.DIAS_MAXIMO_RETRASO,
            "mora_por_dia": settings.MORA_POR_DIA_SOLES,
        }
        
        return ctx


class PeliculaDetailView(DetailView, PrivateMixin):
    """DetailView de película con métricas (veces alquilada)."""

    model = Pelicula
    template_name = "tienda/pelicula_detail.html"
    context_object_name = "pelicula"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        pelicula = self.get_object()
        ctx["veces_alquilada"] = Alquiler.objects.filter(pelicula=pelicula).count()
        ctx["ingresos_totales"] = (
            Alquiler.objects.filter(pelicula=pelicula, pagado=True)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )
        ctx["alquileres_pendientes"] = Alquiler.objects.filter(pelicula=pelicula, pagado=False).count()
        return ctx


class SimularVentasFormView(FormView, PrivateMixin):
    """FormView para simulación de ventas con resumen al finalizar."""

    form_class = SimularVentasForm
    template_name = "tienda/simular_ventas_form.html"
    success_url = reverse_lazy("ventas_simular_resultado")

    def form_valid(self, form):
        self.request.session["simulacion_numero"] = form.cleaned_data["numero_ventas"]
        self.request.session["simulacion_desde"] = str(form.cleaned_data["desde"])
        self.request.session["simulacion_hasta"] = str(form.cleaned_data["hasta"])
        return super().form_valid(form)


class DashboardTemplateView(TemplateView, PrivateMixin):
    """TemplateView de dashboard con KPIs."""

    template_name = "tienda/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        hoy = timezone.localdate()

        # KPIs
        ctx["total_peliculas"] = Pelicula.objects.filter(is_active=True).count()
        ctx["total_clientes"] = Cliente.objects.filter(is_active=True).count()
        ctx["alquileres_pendientes"] = Alquiler.objects.filter(pagado=False).count()
        ctx["alquileres_hoy"] = Alquiler.objects.filter(fecha_alquiler=hoy).count()

        # Ingresos
        ctx["ingresos_totales"] = (
            Alquiler.objects.filter(pagado=True)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )
        ctx["ingresos_hoy"] = (
            Alquiler.objects.filter(pagado=True, fecha_alquiler=hoy)
            .aggregate(total=Sum("precio"))
            .get("total") or 0
        )

        # Top películas
        ctx["top_5_peliculas"] = (
            Pelicula.objects.annotate(total_alquileres=Count("alquileres"))
            .filter(is_active=True)
            .order_by("-total_alquileres")[:5]
        )

        # Películas poco alquiladas (stock bajo o nunca alquiladas)
        ctx["peliculas_bajo_stock"] = Pelicula.objects.filter(is_active=True, stock__lte=2)

        # Cierre de caja hoy
        ctx["cierre_hoy"] = CierreCaja.objects.filter(fecha=hoy).first()

        return ctx


class ClienteRestoreView(View, PrivateMixin):
    """Vista para restaurar clientes eliminados (borrado lógico)."""

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        cliente = Cliente.objects.get(pk=pk)
        cliente.is_active = True
        cliente.save()
        return redirect("cliente_list")


class PeliculaRestoreView(View, PrivateMixin):
    """Vista para restaurar películas eliminadas (borrado lógico)."""

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        pelicula = Pelicula.objects.get(pk=pk)
        pelicula.is_active = True
        pelicula.save()
        return redirect("pelicula_list")


class CierreCajaView(View, PrivateMixin):
    """Vista para cerrar caja diaria y bloquear nuevas ventas del día."""

    template_name = "tienda/cierre_caja.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        hoy = timezone.localdate()
        cierre = CierreCaja.objects.filter(fecha=hoy).first()

        if cierre:
            return render(request, self.template_name, {"cierre": cierre, "ya_cerrado": True})

        # Calcular totales del día
        alquileres_hoy = Alquiler.objects.filter(pagado=True, fecha_alquiler=hoy)
        total_ingresos = alquileres_hoy.aggregate(total=Sum("precio")).get("total") or Decimal("0")
        cantidad = alquileres_hoy.count()

        return render(
            request,
            self.template_name,
            {
                "fecha": hoy,
                "total_ingresos": total_ingresos,
                "cantidad_transacciones": cantidad,
                "ya_cerrado": False,
            },
        )

    def post(self, request: HttpRequest) -> HttpResponse:
        hoy = timezone.localdate()

        # Verificar si ya existe cierre para hoy
        cierre, created = CierreCaja.objects.get_or_create(fecha=hoy)

        if not created and cierre.bloqueado:
            return render(request, self.template_name, {"error": "La caja ya está cerrada para hoy."})

        # Calcular totales
        alquileres_hoy = Alquiler.objects.filter(pagado=True, fecha_alquiler=hoy)
        cierre.total_ingresos = alquileres_hoy.aggregate(total=Sum("precio")).get("total") or Decimal("0")
        cierre.cantidad_transacciones = alquileres_hoy.count()
        cierre.bloqueado = True
        cierre.descripcion = request.POST.get("descripcion", "")
        cierre.save()

        return render(request, self.template_name, {"cierre": cierre, "ya_cerrado": True, "success": True})


class ClienteListWithDeletedView(ListView, PrivateMixin):
    """ListView de clientes incluyendo eliminados (borrados lógicamente), solo para admin."""

    model = Cliente
    template_name = "tienda/cliente_list_with_deleted.html"
    context_object_name = "clientes"

    def get_queryset(self):
        # Mostrar todos, incluyendo eliminados
        return Cliente.objects.all().order_by("-is_active", "nombre")


class PeliculaListWithDeletedView(ListView, PrivateMixin):
    """ListView de películas incluyendo eliminadas (borradas lógicamente), solo para admin."""

    model = Pelicula
    template_name = "tienda/pelicula_list_with_deleted.html"
    context_object_name = "peliculas"

    def get_queryset(self):
        # Mostrar todas, incluyendo eliminadas
        return Pelicula.objects.all().order_by("-is_active", "titulo")


class AuditoriaView(PaginationOrderingMixin, PrivateMixin):
    """Vista de auditoría para seguimiento de acciones recientes."""
    
    model = EventoAuditoria
    template_name = "tienda/auditoria.html"
    context_object_name = "eventos"
    paginate_by = 50
    ordering = ["-datetime"]
    
    def get_queryset(self):
        """Filtrar eventos por usuario si se proporciona como querystring."""
        qs = super().get_queryset()
        usuario = self.request.GET.get("usuario", "")
        if usuario:
            qs = qs.filter(usuario=usuario)
        tipo_evento = self.request.GET.get("tipo", "")
        if tipo_evento:
            qs = qs.filter(tipo_evento=tipo_evento)
        return qs
    
    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["usuarios_unicos"] = (
            EventoAuditoria.objects.filter(usuario__isnull=False)
            .values_list("usuario", flat=True)
            .distinct()
        )
        ctx["tipos_evento"] = EventoAuditoria.TIPOS_EVENTO
        ctx["filtro_usuario"] = self.request.GET.get("usuario", "")
        ctx["filtro_tipo"] = self.request.GET.get("tipo", "")
        return ctx
