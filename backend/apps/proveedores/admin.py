from django.contrib import admin
from .models import Proveedor, Compra, DetalleCompra


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'telefono', 'email', 'activo']
    list_filter = ['activo']
    search_fields = ['nombre', 'telefono']


class DetalleCompraInline(admin.TabularInline):
    model = DetalleCompra
    extra = 1


@admin.register(Compra)
class CompraAdmin(admin.ModelAdmin):
    list_display = ['id', 'proveedor', 'fecha', 'total', 'usuario']
    list_filter = ['fecha']
    search_fields = ['proveedor__nombre']
    inlines = [DetalleCompraInline]
