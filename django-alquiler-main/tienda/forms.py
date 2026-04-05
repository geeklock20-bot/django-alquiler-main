from __future__ import annotations

import csv
import datetime
from decimal import Decimal
from io import TextIOWrapper

from django import forms
from django.conf import settings

from .models import Alquiler, Categoria, Cliente, Pelicula


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = ["nombre", "descripcion"]
        help_texts = {
            "nombre": "Nombre de la categoría.",
            "descripcion": "Descripción opcional para esta categoría.",
        }


class ClienteForm(forms.ModelForm):
    class Meta:
        model = Cliente
        fields = ["nombre", "email", "telefono", "dni"]
        help_texts = {
            "nombre": "Nombre completo del cliente.",
            "email": "Correo electrónico del cliente (opcional).",
            "telefono": "Teléfono de contacto (opcional).",
            "dni": "DNI de 8 dígitos, único por cliente.",
        }


class PeliculaForm(forms.ModelForm):
    class Meta:
        model = Pelicula
        fields = ["titulo", "anio", "categoria", "precio_alquiler"]
        help_texts = {
            "titulo": "Título completo de la película.",
            "anio": "Año de estreno; no puede superar el año actual.",
            "categoria": "Categoría a la que pertenece la película.",
            "precio_alquiler": "Precio de alquiler mínimo configurable en settings.",
        }

    def clean_titulo(self):
        titulo = self.cleaned_data.get("titulo", "")
        titulo = titulo.strip()
        if not titulo:
            raise forms.ValidationError("El título no puede estar vacío.")
        return titulo

    def clean_anio(self):
        anio = self.cleaned_data.get("anio")
        current_year = datetime.date.today().year
        if anio and anio > current_year:
            raise forms.ValidationError("El año no puede ser mayor al año actual.")
        return anio

    def clean_precio_alquiler(self):
        precio = self.cleaned_data.get("precio_alquiler")
        minimo = getattr(settings, "PRECIO_MINIMO_ALQUILER", Decimal("0.50"))
        if precio is not None and precio < minimo:
            raise forms.ValidationError(f"El precio mínimo permitido es {minimo}.")
        return precio

    def clean(self):
        """Validaciones de negocio para película"""
        cleaned_data = super().clean()
        
        # Validar stock mínimo (parámetro de negocio)
        stock = cleaned_data.get("stock", 0) if "stock" in self.cleaned_data else 0
        if stock < settings.STOCK_MINIMO_PELICULA:
            raise forms.ValidationError(
                f"El stock mínimo debe ser {settings.STOCK_MINIMO_PELICULA}. "
                f"Stock ingresado: {stock}"
            )
        
        return cleaned_data


class AlquilerCreateForm(forms.ModelForm):
    class Meta:
        model = Alquiler
        fields = ["cliente", "pelicula", "metodo_pago", "comentarios"]
        help_texts = {
            "cliente": "Seleccione el cliente que realizará el alquiler.",
            "pelicula": "Seleccione la película que desea alquilar.",
            "metodo_pago": "Método de pago opcional para este alquiler.",
            "comentarios": "Notas u observaciones sobre el alquiler.",
        }

    def clean(self):
        """Validaciones de negocio para crear alquiler"""
        cleaned_data = super().clean()
        cliente = cleaned_data.get("cliente")
        pelicula = cleaned_data.get("pelicula")

        if cliente and pelicula:
            # Validar stock mínimo (parámetro de negocio)
            stock_minimo = settings.STOCK_MINIMO_PELICULA
            if pelicula.stock < stock_minimo:
                raise forms.ValidationError(
                    f"Stock insuficiente. Mínimo requerido: {stock_minimo}, Stock actual: {pelicula.stock}"
                )

            # Validar límite de alquileres pendientes (parámetro de negocio)
            alquileres_pendientes = Alquiler.objects.filter(
                cliente=cliente,
                pagado=False
            ).count()
            limite_pendientes = settings.LIMITE_ALQUILERES_PENDIENTES
            
            if alquileres_pendientes >= limite_pendientes:
                raise forms.ValidationError(
                    f"El cliente tiene demasiados alquileres sin pagar. "
                    f"Límite: {limite_pendientes}, Actuales: {alquileres_pendientes}. "
                    f"Por favor, complete los pagos anteriores."
                )

        return cleaned_data


class MarcarPagadoForm(forms.Form):
    fecha_devolucion = forms.DateField(
        required=False,
        label="Fecha de devolución (opcional)",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Dejar vacío si la devolución se realiza hoy.",
    )

    def __init__(self, *args, alquiler: Alquiler | None = None, **kwargs):
        self.alquiler = alquiler
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned = super().clean()
        fecha_devolucion = cleaned.get("fecha_devolucion")

        if fecha_devolucion and self.alquiler and fecha_devolucion < self.alquiler.fecha_alquiler:
            raise forms.ValidationError("La fecha de devolución no puede ser anterior a la fecha de alquiler.")

        return cleaned


class SimularVentasForm(forms.Form):
    numero_ventas = forms.IntegerField(
        min_value=1,
        max_value=200,
        label="Cantidad de ventas a simular",
        help_text="Número de ventas a generar para la simulación.",
    )
    desde = forms.DateField(
        required=False,
        label="Desde (opcional)",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Fecha inicial del periodo de simulación.",
    )
    hasta = forms.DateField(
        required=False,
        label="Hasta (opcional)",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Fecha final del periodo de simulación.",
    )

    def clean(self):
        cleaned = super().clean()
        desde = cleaned.get("desde")
        hasta = cleaned.get("hasta")

        if desde and hasta and desde > hasta:
            raise forms.ValidationError("La fecha 'Desde' no puede ser posterior a 'Hasta'.")

        if not desde and not hasta:
            today = datetime.date.today()
            cleaned["desde"] = today
            cleaned["hasta"] = today

        return cleaned


class AlquilerSearchForm(forms.Form):
    cliente = forms.ModelChoiceField(
        queryset=Cliente.objects.all(),
        required=False,
        label="Cliente",
        help_text="Filtrar por cliente.",
    )
    pelicula = forms.ModelChoiceField(
        queryset=Pelicula.objects.all(),
        required=False,
        label="Película",
        help_text="Filtrar por película.",
    )
    estado = forms.ChoiceField(
        choices=[("", "Todos"), ("pendiente", "Pendiente"), ("pagado", "Pagado"), ("anulado", "Anulado")],
        required=False,
        label="Estado",
        help_text="Filtrar por estado del alquiler.",
    )
    fecha_desde = forms.DateField(
        required=False,
        label="Fecha desde",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Buscar alquileres con fecha de alquiler igual o posterior a esta fecha.",
    )
    fecha_hasta = forms.DateField(
        required=False,
        label="Fecha hasta",
        widget=forms.DateInput(attrs={"type": "date"}),
        help_text="Buscar alquileres con fecha de alquiler igual o anterior a esta fecha.",
    )

    def clean(self):
        cleaned = super().clean()
        fecha_desde = cleaned.get("fecha_desde")
        fecha_hasta = cleaned.get("fecha_hasta")

        if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
            raise forms.ValidationError("La fecha desde no puede ser posterior a la fecha hasta.")

        return cleaned


class CobroMasivoForm(forms.Form):
    alquiler_ids = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 4}),
        label="IDs de alquiler",
        help_text="Ingrese IDs de alquiler separados por comas para marcar como pagados.",
    )

    def clean_alquiler_ids(self):
        raw = self.cleaned_data["alquiler_ids"]
        ids = [segment.strip() for segment in raw.split(",") if segment.strip()]
        if not ids:
            raise forms.ValidationError("Debe ingresar al menos un ID de alquiler.")

        try:
            return [int(value) for value in ids]
        except ValueError:
            raise forms.ValidationError("Los IDs deben ser números enteros separados por comas.")


class ClienteCSVImportForm(forms.Form):
    csv_file = forms.FileField(
        label="Archivo CSV",
        help_text="Suba un archivo CSV con columnas: nombre,email,telefono,dni.",
    )

    def clean_csv_file(self):
        uploaded = self.cleaned_data["csv_file"]
        try:
            wrapper = TextIOWrapper(uploaded.file, encoding="utf-8")
            reader = csv.DictReader(wrapper)
        except Exception as exc:
            raise forms.ValidationError("No se pudo leer el CSV: %s" % exc)

        rows = []
        required_fields = {"nombre"}
        for index, row in enumerate(reader, start=1):
            if not row.get("nombre") or not row["nombre"].strip():
                raise forms.ValidationError(f"Fila {index}: el campo 'nombre' es obligatorio.")
            dni = row.get("dni", "").strip()
            if dni and len(dni) != 8:
                raise forms.ValidationError(f"Fila {index}: el DNI debe tener 8 dígitos.")
            rows.append(
                {
                    "nombre": row["nombre"].strip(),
                    "email": row.get("email", "").strip() or None,
                    "telefono": row.get("telefono", "").strip() or "",
                    "dni": dni or None,
                }
            )

        if not rows:
            raise forms.ValidationError("El archivo CSV está vacío o no contiene filas válidas.")

        return rows


class PrecioCategoriaForm(forms.Form):
    categoria = forms.ModelChoiceField(
        queryset=Categoria.objects.all(),
        required=True,
        label="Categoría",
        help_text="Seleccione la categoría para actualizar precios.",
    )
    porcentaje = forms.DecimalField(
        label="Ajuste porcentual",
        min_value=-100,
        max_value=1000,
        help_text="Porcentaje de ajuste: 10 para aumentar un 10%, -5 para bajar un 5%.",
    )

