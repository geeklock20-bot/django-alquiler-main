import datetime
import random
from decimal import Decimal, InvalidOperation

from django.contrib.auth.forms import UserCreationForm
from django.db.models import Avg, Count, Q, Sum
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from .forms import (
    AlquilerCreateForm,
    AlquilerSearchForm,
    CategoriaForm,
    ClienteCSVImportForm,
    ClienteForm,
    CobroMasivoForm,
    MarcarPagadoForm,
    PeliculaForm,
    PrecioCategoriaForm,
    SimularVentasForm,
)
from .models import Alquiler, Categoria, Cliente, Pelicula
from .mixins import SoftDeleteMixin


def index(request: HttpRequest) -> HttpResponse:
    total_peliculas = Pelicula.objects.count()
    total_clientes = Cliente.objects.count()
    alquileres_pendientes = Alquiler.objects.filter(pagado=False).count()
    ingresos = (
        Alquiler.objects.filter(pagado=True)
        .aggregate(total=Sum("precio"))
        .get("total")
        or 0
    )

    return render(
        request,
        "tienda/index.html",
        {
            "total_peliculas": total_peliculas,
            "total_clientes": total_clientes,
            "alquileres_pendientes": alquileres_pendientes,
            "ingresos": ingresos,
        },
    )


class CategoriaListView(ListView):
    model = Categoria
    template_name = "tienda/categoria_list.html"
    context_object_name = "categorias"


class CategoriaCreateView(CreateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "tienda/categoria_form.html"
    success_url = reverse_lazy("categoria_list")


class CategoriaUpdateView(UpdateView):
    model = Categoria
    form_class = CategoriaForm
    template_name = "tienda/categoria_form.html"
    success_url = reverse_lazy("categoria_list")


class CategoriaDeleteView(DeleteView):
    model = Categoria
    template_name = "tienda/categoria_confirm_delete.html"
    success_url = reverse_lazy("categoria_list")


class ClienteListView(SoftDeleteMixin, ListView):
    model = Cliente
    template_name = "tienda/cliente_list.html"
    context_object_name = "clientes"


class ClienteCreateView(CreateView):
    model = Cliente
    form_class = ClienteForm
    template_name = "tienda/cliente_form.html"
    success_url = reverse_lazy("cliente_list")


class ClienteUpdateView(UpdateView):
    model = Cliente
    form_class = ClienteForm
    template_name = "tienda/cliente_form.html"
    success_url = reverse_lazy("cliente_list")


class ClienteDeleteView(View):
    """Implementar borrado lógico (soft delete) en lugar de borrado físico."""

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        cliente = get_object_or_404(Cliente, pk=pk)
        cliente.is_active = False
        cliente.save()
        return redirect("cliente_list")

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        cliente = get_object_or_404(Cliente, pk=pk)
        return render(request, "tienda/cliente_confirm_delete.html", {"cliente": cliente})


class PeliculaListView(SoftDeleteMixin, ListView):
    model = Pelicula
    template_name = "tienda/pelicula_list.html"
    context_object_name = "peliculas"

    def get_queryset(self):
        qs = super().get_queryset().select_related("categoria")
        anio = self.request.GET.get("anio")
        categoria = self.request.GET.get("categoria")
        precio_min = self.request.GET.get("precio_min")
        precio_max = self.request.GET.get("precio_max")

        if anio:
            qs = qs.filter(anio=anio)
        if categoria:
            qs = qs.filter(categoria_id=categoria)

        try:
            if precio_min:
                qs = qs.filter(precio_alquiler__gte=Decimal(precio_min))
        except InvalidOperation:
            pass

        try:
            if precio_max:
                qs = qs.filter(precio_alquiler__lte=Decimal(precio_max))
        except InvalidOperation:
            pass

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categorias"] = Categoria.objects.all()
        ctx["filtros"] = {
            "anio": self.request.GET.get("anio", ""),
            "categoria": self.request.GET.get("categoria", ""),
            "precio_min": self.request.GET.get("precio_min", ""),
            "precio_max": self.request.GET.get("precio_max", ""),
        }
        return ctx


class PeliculaCreateView(CreateView):
    model = Pelicula
    form_class = PeliculaForm
    template_name = "tienda/pelicula_form.html"
    success_url = reverse_lazy("pelicula_list")


class PeliculaUpdateView(UpdateView):
    model = Pelicula
    form_class = PeliculaForm
    template_name = "tienda/pelicula_form.html"
    success_url = reverse_lazy("pelicula_list")


class PeliculaDeleteView(View):
    """Implementar borrado lógico (soft delete) en lugar de borrado físico."""

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        pelicula = get_object_or_404(Pelicula, pk=pk)
        pelicula.is_active = False
        pelicula.save()
        return redirect("pelicula_list")

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        pelicula = get_object_or_404(Pelicula, pk=pk)
        return render(request, "tienda/pelicula_confirm_delete.html", {"pelicula": pelicula})


class AlquilerCreateView(CreateView):
    model = Alquiler
    form_class = AlquilerCreateForm
    template_name = "tienda/alquiler_form.html"
    success_url = reverse_lazy("alquiler_list")


class AlquilerListView(ListView):
    model = Alquiler
    template_name = "tienda/alquiler_list.html"
    context_object_name = "alquileres"
    paginate_by = 20

    def get_queryset(self):
        qs = super().get_queryset().select_related("cliente", "pelicula", "pelicula__categoria")
        form = AlquilerSearchForm(self.request.GET)

        if form.is_valid():
            cliente = form.cleaned_data.get("cliente")
            pelicula = form.cleaned_data.get("pelicula")
            estado = form.cleaned_data.get("estado")
            fecha_desde = form.cleaned_data.get("fecha_desde")
            fecha_hasta = form.cleaned_data.get("fecha_hasta")

            if cliente:
                qs = qs.filter(cliente=cliente)
            if pelicula:
                qs = qs.filter(pelicula=pelicula)
            if estado:
                qs = qs.filter(estado=estado)
            if fecha_desde:
                qs = qs.filter(fecha_alquiler__gte=fecha_desde)
            if fecha_hasta:
                qs = qs.filter(fecha_alquiler__lte=fecha_hasta)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_form"] = AlquilerSearchForm(self.request.GET)
        return ctx


class MarcarPagadoView(View):
    template_name = "tienda/marcar_pagado.html"

    def get(self, request: HttpRequest, pk: int) -> HttpResponse:
        alquiler = get_object_or_404(Alquiler, pk=pk)
        form = MarcarPagadoForm(alquiler=alquiler)
        return render(request, self.template_name, {"alquiler": alquiler, "form": form})

    def post(self, request: HttpRequest, pk: int) -> HttpResponse:
        alquiler = get_object_or_404(Alquiler, pk=pk)
        form = MarcarPagadoForm(request.POST, alquiler=alquiler)
        if form.is_valid():
            alquiler.marcar_pagado(fecha_devolucion=form.cleaned_data.get("fecha_devolucion"))
            return redirect("alquiler_list")
        return render(request, self.template_name, {"alquiler": alquiler, "form": form})


class VentasListView(ListView):
    model = Alquiler
    template_name = "tienda/ventas_list.html"
    context_object_name = "ventas"

    def get_queryset(self):
        return (
            Alquiler.objects.filter(pagado=True)
            .select_related("cliente", "pelicula", "pelicula__categoria")
            .order_by("-fecha_alquiler")
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["total_ingresos"] = self.get_queryset().aggregate(total=Sum("precio")).get("total") or 0
        return ctx


class EstadisticasView(View):
    template_name = "tienda/estadisticas.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        hoy = timezone.localdate()
        year = request.GET.get("year")
        month = request.GET.get("month")
        try:
            year = int(year) if year else hoy.year
            month = int(month) if month else hoy.month
        except (TypeError, ValueError):
            year = hoy.year
            month = hoy.month

        desde = request.GET.get("desde")
        hasta = request.GET.get("hasta")
        try:
            if desde:
                desde_fecha = datetime.date.fromisoformat(desde)
            else:
                desde_fecha = hoy - datetime.timedelta(days=30)
        except ValueError:
            desde_fecha = hoy - datetime.timedelta(days=30)

        try:
            if hasta:
                hasta_fecha = datetime.date.fromisoformat(hasta)
            else:
                hasta_fecha = hoy
        except ValueError:
            hasta_fecha = hoy

        top_10_peliculas = (
            Pelicula.objects.annotate(total_alquileres=Count("alquileres"))
            .select_related("categoria")
            .order_by("-total_alquileres", "titulo")[:10]
        )
        ingresos_por_categoria = (
            Alquiler.objects.filter(pagado=True)
            .values("pelicula__categoria__nombre")
            .annotate(total_ingresos=Sum("precio"))
            .order_by("-total_ingresos")
        )
        clientes_sin_alquileres = (
            Cliente.objects.annotate(total_alquileres=Count("alquileres"))
            .filter(total_alquileres=0)
        )
        ticket_promedio = (
            Alquiler.objects.filter(pagado=True).aggregate(promedio=Avg("precio")).get("promedio") or 0
        )
        alquileres_vencidos = (
            Alquiler.objects.filter(pagado=False, fecha_devolucion__lt=hoy)
            .select_related("cliente", "pelicula")
            .order_by("fecha_devolucion")
        )
        cliente_rank_mes = (
            Alquiler.objects.filter(
                pagado=True,
                fecha_alquiler__year=year,
                fecha_alquiler__month=month,
            )
            .values("cliente__nombre")
            .annotate(total_gasto=Sum("precio"))
            .order_by("-total_gasto")
        )
        ventas_diarias = (
            Alquiler.objects.filter(pagado=True, fecha_alquiler__range=(desde_fecha, hasta_fecha))
            .values("fecha_alquiler")
            .annotate(total=Sum("precio"), cantidad=Count("pk"))
            .order_by("fecha_alquiler")
        )

        return render(
            request,
            self.template_name,
            {
                "top_10_peliculas": top_10_peliculas,
                "ingresos_por_categoria": ingresos_por_categoria,
                "clientes_sin_alquileres": clientes_sin_alquileres,
                "ticket_promedio": ticket_promedio,
                "alquileres_vencidos": alquileres_vencidos,
                "cliente_rank_mes": cliente_rank_mes,
                "ventas_diarias": ventas_diarias,
                "filtros_fechas": {
                    "desde": desde_fecha.isoformat(),
                    "hasta": hasta_fecha.isoformat(),
                    "year": year,
                    "month": month,
                },
            },
        )


class CobroMasivoView(View):
    template_name = "tienda/cobro_masivo.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": CobroMasivoForm()})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = CobroMasivoForm(request.POST)
        if form.is_valid():
            ids = form.cleaned_data["alquiler_ids"]
            alquileres = Alquiler.objects.filter(pk__in=ids, pagado=False)
            updated = 0
            for alquiler in alquileres:
                alquiler.marcar_pagado()
                updated += 1
            return render(request, self.template_name, {"form": form, "success": f"{updated} alquileres marcados como pagados."})
        return render(request, self.template_name, {"form": form})


class ClienteImportCSVView(View):
    template_name = "tienda/cliente_import_csv.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": ClienteCSVImportForm()})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = ClienteCSVImportForm(request.POST, request.FILES)
        if form.is_valid():
            clientes = form.cleaned_data["csv_file"]
            created = 0
            errors = []
            for index, row in enumerate(clientes, start=1):
                try:
                    cliente = Cliente(**row)
                    cliente.full_clean()
                    cliente.save()
                    created += 1
                except Exception as exc:
                    errors.append(f"Fila {index}: {exc}")
            return render(
                request,
                self.template_name,
                {"form": form, "success": f"Se importaron {created} clientes.", "errors": errors},
            )
        return render(request, self.template_name, {"form": form})


class PrecioCategoriaView(View):
    template_name = "tienda/precios_categoria.html"

    def get(self, request: HttpRequest) -> HttpResponse:
        return render(request, self.template_name, {"form": PrecioCategoriaForm()})

    def post(self, request: HttpRequest) -> HttpResponse:
        form = PrecioCategoriaForm(request.POST)
        if form.is_valid():
            categoria = form.cleaned_data["categoria"]
            porcentaje = form.cleaned_data["porcentaje"]
            peliculas = Pelicula.objects.filter(categoria=categoria)
            updated = 0
            for pelicula in peliculas:
                pelicula.precio_alquiler = pelicula.precio_alquiler * (1 + porcentaje / 100)
                pelicula.save()
                updated += 1
            return render(
                request,
                self.template_name,
                {"form": form, "success": f"Se actualizaron {updated} películas en la categoría {categoria.nombre}."},
            )
        return render(request, self.template_name, {"form": form})


def simular_ventas(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = SimularVentasForm(request.POST)
        if form.is_valid():
            numero = form.cleaned_data["numero_ventas"]
            desde = form.cleaned_data["desde"]
            hasta = form.cleaned_data["hasta"]

            clientes = list(Cliente.objects.all())
            peliculas = list(Pelicula.objects.all())

            if not clientes or not peliculas:
                return render(
                    request,
                    "tienda/simular_ventas.html",
                    {"form": form, "error": "Necesitas al menos 1 cliente y 1 película para simular."},
                )

            # Generamos fechas aleatorias en el rango.
            alquileres_creados = 0
            delta_dias = (hasta - desde).days if hasta >= desde else 0

            for _ in range(numero):
                cliente = random.choice(clientes)
                pelicula = random.choice(peliculas)

                offset = random.randint(0, max(delta_dias, 0))
                fecha_alquiler = desde + datetime.timedelta(days=offset)

                # En esta versión simple, una "venta" es un alquiler marcado como pagado.
                fecha_devolucion = fecha_alquiler + datetime.timedelta(days=random.randint(0, 7))
                Alquiler.objects.create(
                    cliente=cliente,
                    pelicula=pelicula,
                    fecha_alquiler=fecha_alquiler,
                    pagado=True,
                    fecha_devolucion=fecha_devolucion,
                )
                alquileres_creados += 1

            return redirect("ventas_list")
    else:
        form = SimularVentasForm(
            initial={
                "numero_ventas": 10,
                "desde": timezone.localdate(),
                "hasta": timezone.localdate(),
            }
        )

    return render(request, "tienda/simular_ventas.html", {"form": form})

