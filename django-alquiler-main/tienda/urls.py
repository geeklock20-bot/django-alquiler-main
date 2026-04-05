from django.urls import path

from . import views
from . import advanced_views

app_name = 'tienda'

urlpatterns = [
    # Inicio
    path("", views.index, name="index"),
    
    # Categorías (CRUD)
    path("categorias/", views.CategoriaListView.as_view(), name="categoria_list"),
    path("categorias/nueva/", views.CategoriaCreateView.as_view(), name="categoria_create"),
    path("categorias/<int:pk>/editar/", views.CategoriaUpdateView.as_view(), name="categoria_update"),
    path("categorias/<int:pk>/eliminar/", views.CategoriaDeleteView.as_view(), name="categoria_delete"),
    
    # Películas (CRUD + Bloque D)
    path("peliculas/", views.PeliculaListView.as_view(), name="pelicula_list"),
    path("peliculas/nueva/", views.PeliculaCreateView.as_view(), name="pelicula_create"),
    path("peliculas/<int:pk>/", advanced_views.PeliculaDetailView.as_view(), name="pelicula_detail"),
    path("peliculas/<int:pk>/editar/", views.PeliculaUpdateView.as_view(), name="pelicula_update"),
    path("peliculas/<int:pk>/eliminar/", views.PeliculaDeleteView.as_view(), name="pelicula_delete"),
    path("peliculas/eliminadas/", advanced_views.PeliculaListWithDeletedView.as_view(), name="pelicula_list_deleted"),
    path("peliculas/<int:pk>/restaurar/", advanced_views.PeliculaRestoreView.as_view(), name="pelicula_restore"),
    
    # Clientes (CRUD + Bloque D)
    path("clientes/", views.ClienteListView.as_view(), name="cliente_list"),
    path("clientes/nuevo/", views.ClienteCreateView.as_view(), name="cliente_create"),
    path("clientes/<int:pk>/", advanced_views.ClienteDetailView.as_view(), name="cliente_detail"),
    path("clientes/<int:pk>/editar/", views.ClienteUpdateView.as_view(), name="cliente_update"),
    path("clientes/<int:pk>/eliminar/", views.ClienteDeleteView.as_view(), name="cliente_delete"),
    path("clientes/eliminados/", advanced_views.ClienteListWithDeletedView.as_view(), name="cliente_list_deleted"),
    path("clientes/<int:pk>/restaurar/", advanced_views.ClienteRestoreView.as_view(), name="cliente_restore"),
    
    # Alquileres (CRUD)
    path("alquileres/", views.AlquilerListView.as_view(), name="alquiler_list"),
    path("alquileres/nuevo/", views.AlquilerCreateView.as_view(), name="alquiler_create"),
    path("alquileres/<int:pk>/marcar-pagado/", views.MarcarPagadoView.as_view(), name="alquiler_marcar_pagado"),
    
    # Ventas
    path("ventas/", views.VentasListView.as_view(), name="ventas_list"),
    path("ventas/simular/", views.simular_ventas, name="ventas_simular"),
    path("ventas/simular-formulario/", advanced_views.SimularVentasFormView.as_view(), name="ventas_simular_form"),
    
    # Análisis y reporting
    path("estadisticas/", views.EstadisticasView.as_view(), name="estadisticas"),
    path("dashboard/", advanced_views.DashboardTemplateView.as_view(), name="dashboard"),
    path("auditoria/", advanced_views.AuditoriaView.as_view(), name="auditoria"),
    
    # Operaciones especiales
    path("alquileres/cobro-masivo/", views.CobroMasivoView.as_view(), name="alquileres_cobro_masivo"),
    path("clientes/importar-csv/", views.ClienteImportCSVView.as_view(), name="clientes_importar_csv"),
    path("peliculas/precios-categoria/", views.PrecioCategoriaView.as_view(), name="peliculas_precios_categoria"),
    path("cierre-caja/", advanced_views.CierreCajaView.as_view(), name="cierre_caja"),
]

