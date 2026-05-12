from django.urls import path
from . import views

urlpatterns = [
    path('ventas/', views.reporte_ventas, name='reporte-ventas'),
    path('productos-mas-vendidos/', views.reporte_productos_mas_vendidos, name='reporte-productos-mas-vendidos'),
    path('clientes-frecuentes/', views.reporte_clientes_frecuentes, name='reporte-clientes-frecuentes'),
    path('stock-bajo/', views.reporte_stock_bajo, name='reporte-stock-bajo'),
    path('mermas/', views.reporte_mermas, name='reporte-mermas'),
    path('ganancias/', views.reporte_ganancias, name='reporte-ganancias'),
]
