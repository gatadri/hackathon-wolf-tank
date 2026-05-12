from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'pedidos', views.PedidoViewSet, basename='pedido')
router.register(r'fechas-especiales', views.FechaEspecialViewSet, basename='fecha-especial')

urlpatterns = [
    path('', include(router.urls)),
]
