from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'clientes', views.ClienteViewSet, basename='cliente')
router.register(r'fechas-importantes', views.ClienteFechaImportanteViewSet, basename='fecha-importante')

urlpatterns = [
    path('', include(router.urls)),
]
