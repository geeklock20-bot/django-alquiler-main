"""Señales para Bloque H - Transacciones y trazabilidad."""

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone

from .models import Alquiler, Cliente, Pelicula, EventoAuditoria


@receiver(post_save, sender=Alquiler)
def registrar_cambio_alquiler(sender, instance, created, **kwargs):
    """Registra cambios en alquileres para auditoría."""
    tipo = "crear" if created else "editar"
    descripcion = f"Alquiler de {instance.pelicula.titulo} a {instance.cliente.nombre}"
    
    if created and instance.pagado:
        tipo = "pagar"
        descripcion = f"Alquiler pagado: {instance.pelicula.titulo} ({instance.cliente.nombre})"

    EventoAuditoria.objects.create(
        usuario="sistema",
        tipo_evento=tipo,
        modelo="Alquiler",
        objeto_id=instance.pk,
        descripcion=descripcion,
    )


@receiver(post_save, sender=Cliente)
def registrar_cambio_cliente(sender, instance, created, **kwargs):
    """Registra cambios en clientes."""
    tipo = "crear" if created else "editar"
    descripcion = f"Cliente: {instance.nombre} ({'Restaurado' if not created and instance.is_active else 'Creado'})"
    
    if not created and not instance.is_active:
        tipo = "eliminar"
        descripcion = f"Cliente eliminado: {instance.nombre}"

    EventoAuditoria.objects.create(
        usuario="sistema",
        tipo_evento=tipo,
        modelo="Cliente",
        objeto_id=instance.pk,
        descripcion=descripcion,
    )


@receiver(post_save, sender=Pelicula)
def registrar_cambio_pelicula(sender, instance, created, **kwargs):
    """Registra cambios en películas."""
    tipo = "crear" if created else "editar"
    descripcion = f"Película: {instance.titulo}"

    EventoAuditoria.objects.create(
        usuario="sistema",
        tipo_evento=tipo,
        modelo="Pelicula",
        objeto_id=instance.pk,
        descripcion=descripcion,
    )
