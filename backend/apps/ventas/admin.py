from django.contrib import admin
from .models import Venta, DetalleVenta, Pago


class DetalleVentaInline(admin.TabularInline):
    model = DetalleVenta
    extra = 1


class PagoInline(admin.TabularInline):
    model = Pago
    extra = 1


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = ['id', 'cliente', 'vendedor', 'total', 'estado', 'created_at']
    list_filter = ['estado', 'created_at']
    search_fields = ['cliente__nombre', 'vendedor__nombre']
    inlines = [DetalleVentaInline, PagoInline]
