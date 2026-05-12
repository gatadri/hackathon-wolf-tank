from django.contrib import admin
from .models import Categoria, Producto, MovimientoInventario, Receta, RecetaDetalle


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'tipo']
    list_filter = ['tipo']


class RecetaDetalleInline(admin.TabularInline):
    model = RecetaDetalle
    extra = 1


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nombre', 'categoria', 'stock_actual', 'stock_minimo', 'activo']
    list_filter = ['categoria', 'activo', 'perecible']
    search_fields = ['codigo', 'nombre']


@admin.register(MovimientoInventario)
class MovimientoInventarioAdmin(admin.ModelAdmin):
    list_display = ['producto', 'tipo', 'cantidad', 'usuario', 'fecha_movimiento']
    list_filter = ['tipo', 'fecha_movimiento']
    search_fields = ['producto__nombre', 'motivo']


@admin.register(Receta)
class RecetaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'nombre', 'activo']
    list_filter = ['activo']
    inlines = [RecetaDetalleInline]


@admin.register(RecetaDetalle)
class RecetaDetalleAdmin(admin.ModelAdmin):
    list_display = ['receta', 'producto_material', 'cantidad']
