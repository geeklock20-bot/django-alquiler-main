from decimal import Decimal

from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone
from django.utils.text import slugify
from django.conf import settings
from django.core.exceptions import ValidationError


class Categoria(models.Model):
    nombre = models.CharField(max_length=80, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self) -> str:
        return self.nombre


class Cliente(models.Model):
    nombre = models.CharField(max_length=120)
    email = models.EmailField(blank=True, null=True, unique=True)
    telefono = models.CharField(max_length=30, blank=True)
    dni = models.CharField(
        max_length=8,
        unique=True,
        blank=True,
        null=True,
        validators=[RegexValidator(r"^\d{8}$", "El DNI debe tener 8 dígitos.")],
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self) -> str:
        return self.nombre


class Pelicula(models.Model):
    titulo = models.CharField(max_length=200)
    anio = models.PositiveIntegerField(validators=[MinValueValidator(1900)], verbose_name="Año")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="peliculas")
    precio_alquiler = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal("0"))])
    stock = models.PositiveIntegerField(default=4, validators=[MinValueValidator(0)])
    slug = models.SlugField(unique=True, blank=True, default="")
    duracion_minutos = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    director = models.CharField(max_length=100, blank=True, default="")
    pais_origen = models.CharField(max_length=50, blank=True, default="")
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["titulo", "anio"]
        unique_together = [("titulo", "anio")]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titulo)
        
        # Validar prefijo obligatorio en slug (parámetro de negocio)
        prefijo_requerido = settings.PREFIJO_SLUG_OBLIGATORIO
        if not self.slug.startswith(prefijo_requerido):
            self.slug = f"{prefijo_requerido}-{self.slug}"
        
        super().save(*args, **kwargs)

    def clean(self):
        """Validaciones a nivel de modelo"""
        # Validar stock mínimo (parámetro de negocio)
        if self.stock < settings.STOCK_MINIMO_PELICULA:
            raise ValidationError(
                f"El stock mínimo de una película debe ser {settings.STOCK_MINIMO_PELICULA}. "
                f"Stock actual: {self.stock}"
            )

    def __str__(self) -> str:
        return f"{self.titulo} ({self.anio})"


class MetodoPago(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    descripcion = models.TextField(blank=True)

    class Meta:
        ordering = ["nombre"]

    def __str__(self) -> str:
        return self.nombre


class Alquiler(models.Model):
    ESTADO_CHOICES = [
        ("pendiente", "Pendiente"),
        ("pagado", "Pagado"),
        ("anulado", "Anulado"),
    ]

    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name="alquileres")
    pelicula = models.ForeignKey(Pelicula, on_delete=models.PROTECT, related_name="alquileres")
    metodo_pago = models.ForeignKey(MetodoPago, on_delete=models.SET_NULL, null=True, blank=True)

    # Usamos default para que la simulación pueda fijar fechas explícitas.
    fecha_alquiler = models.DateField(default=timezone.localdate)
    fecha_devolucion = models.DateField(blank=True, null=True)
    pagado = models.BooleanField(default=False)
    estado = models.CharField(max_length=10, choices=ESTADO_CHOICES, default="pendiente")
    fecha_pago = models.DateField(null=True, blank=True)

    # Guardamos el precio en el momento del alquiler para que no cambie si cambia la película.
    precio = models.DecimalField(max_digits=8, decimal_places=2, blank=True, null=True)
    
    # Nuevo campo para comentarios / notas del alquiler (Bloque J - Evidencia Rúbrica)
    comentarios = models.TextField(blank=True, default="", help_text="Notas o comentarios sobre el alquiler")

    class Meta:
        ordering = ["-fecha_alquiler", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["cliente", "pelicula", "fecha_alquiler"], name="unique_alquiler_cliente_pelicula_fecha")
        ]

    def __str__(self) -> str:
        return f"Alquiler: {self.pelicula} - {self.cliente}"

    def get_dias_retraso(self) -> int:
        """Calcula los días de retraso (parámetro de negocio)"""
        if not self.fecha_devolucion or not self.pagado:
            dias_desde_alquiler = (timezone.localdate() - self.fecha_alquiler).days
            dias_maximo = settings.DIAS_MAXIMO_RETRASO
            if dias_desde_alquiler > dias_maximo:
                return dias_desde_alquiler - dias_maximo
        return 0

    def calcular_mora(self) -> Decimal:
        """Calcula la mora por retraso basada en parámetro de negocio"""
        dias_retraso = self.get_dias_retraso()
        mora_por_dia = settings.MORA_POR_DIA_SOLES
        return Decimal(dias_retraso) * mora_por_dia

    def clean(self):
        """Validaciones a nivel de modelo"""
        # Validar límite de alquileres pendientes (parámetro de negocio)
        alquileres_pendientes = Alquiler.objects.filter(
            cliente=self.cliente,
            pagado=False
        ).exclude(pk=self.pk).count()
        
        if alquileres_pendientes >= settings.LIMITE_ALQUILERES_PENDIENTES:
            raise ValidationError(
                f"El cliente tiene demasiados alquileres pendientes. "
                f"Máximo permitido: {settings.LIMITE_ALQUILERES_PENDIENTES}. "
                f"Actuales: {alquileres_pendientes}"
            )
        
        # Validar días máximo de retraso
        if self.fecha_devolucion:
            dias_retraso = self.get_dias_retraso()
            if dias_retraso > 0 and not self.pagado:
                raise ValidationError(
                    f"El alquiler ha excedido el tiempo máximo de retraso "
                    f"({settings.DIAS_MAXIMO_RETRASO} días). "
                    f"Días de retraso: {dias_retraso}. "
                    f"Mora generada: S/. {self.calcular_mora()}"
                )

    def marcar_pagado(self, fecha_devolucion=None) -> None:
        """
        Marca el alquiler como pagado y (opcionalmente) registra la devolución.
        """
        if fecha_devolucion is None:
            fecha_devolucion = timezone.localdate()

        self.pagado = True
        self.fecha_devolucion = fecha_devolucion
        self.save(update_fields=["pagado", "fecha_devolucion"])

    def save(self, *args, **kwargs):
        # Validar stock mínimo (parámetro de negocio)
        if self.pelicula.stock < settings.STOCK_MINIMO_PELICULA:
            raise ValueError(
                f"No es posible alquilar. Stock insuficiente. "
                f"Mínimo: {settings.STOCK_MINIMO_PELICULA}, Actual: {self.pelicula.stock}"
            )

        # Validar límite de alquileres pendientes
        alquileres_pendientes = Alquiler.objects.filter(
            cliente=self.cliente,
            pagado=False
        ).exclude(pk=self.pk).count()
        
        if alquileres_pendientes >= settings.LIMITE_ALQUILERES_PENDIENTES:
            raise ValueError(
                f"Cliente excedió límite de alquileres pendientes. "
                f"Máximo: {settings.LIMITE_ALQUILERES_PENDIENTES}, Actuales: {alquileres_pendientes}"
            )

        if self.precio is None:
            self.precio = self.pelicula.precio_alquiler

        if self.pagado and not self.fecha_pago:
            self.fecha_pago = timezone.localdate()

        if self.fecha_devolucion and self.fecha_devolucion < self.fecha_alquiler:
            raise ValueError("Fecha de devolución no puede ser anterior a fecha de alquiler.")

        super().save(*args, **kwargs)


class CierreCaja(models.Model):
    fecha = models.DateField(default=timezone.localdate, unique=True)
    total_ingresos = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0"))
    cantidad_transacciones = models.PositiveIntegerField(default=0)
    bloqueado = models.BooleanField(default=False, help_text="Si está bloqueado, no se pueden crear nuevas ventas para este día.")
    descripcion = models.TextField(blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-fecha"]

    def __str__(self) -> str:
        return f"Cierre {self.fecha} - Total: {self.total_ingresos}"


class EventoAuditoria(models.Model):
    """Modelo para auditoría de acciones clave en el sistema."""
    
    TIPOS_EVENTO = [
        ('crear', 'Crear'),
        ('editar', 'Editar'),
        ('eliminar', 'Eliminar'),
        ('restaurar', 'Restaurar'),
        ('pagar', 'Marcar pagado'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('error', 'Error'),
    ]
    
    datetime = models.DateTimeField(auto_now_add=True, db_index=True)
    usuario = models.CharField(max_length=150, blank=True, help_text="Usuario que realizó la acción")
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    tipo_evento = models.CharField(max_length=20, choices=TIPOS_EVENTO, default='crear')
    modelo = models.CharField(max_length=100, blank=True, help_text="Nombre del modelo afectado")
    objeto_id = models.PositiveIntegerField(null=True, blank=True)
    descripcion = models.TextField()
    
    class Meta:
        ordering = ["-datetime"]
        indexes = [
            models.Index(fields=["-datetime"]),
            models.Index(fields=["usuario", "-datetime"]),
        ]
    
    def __str__(self) -> str:
        return f"{self.get_tipo_evento_display()} - {self.modelo} ({self.usuario}) - {self.datetime}"
