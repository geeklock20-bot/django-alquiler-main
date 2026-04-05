from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.paginator import Paginator
from django.db.models import QuerySet
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views.generic import ListView


class PrivateMixin(LoginRequiredMixin):
    """Mixin para requerir usuario autenticado en vistas privadas."""

    login_url = "admin:login"
    redirect_field_name = "next"


class PaginationOrderingMixin(ListView):
    """Mixin reusable para paginación y ordenamiento en listados."""

    paginate_by = 20
    ordering_field = "ordering"
    default_ordering = "-id"

    def get_queryset(self) -> QuerySet:
        qs = super().get_queryset()
        ordering = self.request.GET.get(self.ordering_field, self.default_ordering)

        # Whitelist de campos permitidos para ordenar
        allowed_orderings = [f.name for f in self.model._meta.get_fields() if hasattr(f, "name")]
        if ordering.lstrip("-") in allowed_orderings:
            qs = qs.order_by(ordering)
        else:
            qs = qs.order_by(self.default_ordering)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["current_ordering"] = self.request.GET.get(self.ordering_field, self.default_ordering)
        return ctx


class SoftDeleteMixin:
    """Mixin para manejar borrado lógico (is_active)."""

    def get_queryset(self) -> QuerySet:
        qs = super().get_queryset()
        if hasattr(self.model, "is_active"):
            qs = qs.filter(is_active=True)
        return qs
