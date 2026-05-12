from django.contrib import admin
from .models import Cupon


@admin.register(Cupon)
class CuponAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'cliente', 'descuento', 'fecha_expiracion', 'usado']
    list_filter = ['usado', 'fecha_expiracion']
    search_fields = ['codigo', 'cliente__nombre']
