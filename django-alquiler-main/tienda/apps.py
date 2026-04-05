from django.apps import AppConfig


class TiendaConfig(AppConfig):
    name = 'tienda'
    
    def ready(self):
        """Registrar señales cuando la app está lista."""
        import tienda.signals  # noqa: F401
