from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'ventas', views.VentaViewSet, basename='venta')
router.register(r'detalles', views.DetalleVentaViewSet, basename='detalle-venta')
router.register(r'pagos', views.PagoViewSet, basename='pago')

urlpatterns = [
    path('', include(router.urls)),
]
