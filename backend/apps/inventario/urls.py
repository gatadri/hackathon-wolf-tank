from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categorias', views.CategoriaViewSet, basename='categoria')
router.register(r'productos', views.ProductoViewSet, basename='producto')
router.register(r'movimientos', views.MovimientoInventarioViewSet, basename='movimiento')
router.register(r'recetas', views.RecetaViewSet, basename='receta')
router.register(r'recetas-detalle', views.RecetaDetalleViewSet, basename='receta-detalle')

urlpatterns = [
    path('', include(router.urls)),
]
