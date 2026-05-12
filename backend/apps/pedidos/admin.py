from django.contrib import admin
from .models import Pedido, FechaEspecial


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'fecha_entrega', 'hora_entrega', 'estado', 'total']
    list_filter = ['estado', 'fecha_entrega']
    search_fields = ['cliente__nombre', 'descripcion']


@admin.register(FechaEspecial)
class FechaEspecialAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'fecha', 'activo']
    list_filter = ['activo', 'fecha']
