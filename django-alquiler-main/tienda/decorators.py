# Decoradores Personalizados - Reto 15
from functools import wraps
from django.contrib.auth.decorators import user_passes_test
from django.views.decorators.cache import cache_page as django_cache_page
from django.http import JsonResponse
import logging

# Configurar logging para auditoría
logger = logging.getLogger(__name__)


def login_required_ajax(function):
    """Decorador para requerir login en AJAX (Reto 15)"""
    @wraps(function)
    def wrap(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Login required'}, status=401)
        return function(request, *args, **kwargs)
    return wrap


def permission_required(perm):
    """Decorador personalizado de permisos (Reto 15)"""
    def decorator(function):
        @wraps(function)
        def wrap(request, *args, **kwargs):
            if not request.user.has_perm(perm):
                return JsonResponse({'error': 'Permission denied'}, status=403)
            return function(request, *args, **kwargs)
        return wrap
    return decorator


def cache_view(timeout=60):
    """Decorador personalizado de caché (Reto 15, 8)"""
    def decorator(function):
        @wraps(function)
        @django_cache_page(timeout)
        def wrap(request, *args, **kwargs):
            return function(request, *args, **kwargs)
        return wrap
    return decorator


def audit_action(action_type):
    """Decorador para auditar acciones (Reto 15, 99)"""
    def decorator(function):
        @wraps(function)
        def wrap(request, *args, **kwargs):
            # Log de auditoría usando logging de Django
            logger.info(f'Acción: {action_type} by {request.user.username if request.user.is_authenticated else "Anonymous"}')
            return function(request, *args, **kwargs)
        return wrap
    return decorator
