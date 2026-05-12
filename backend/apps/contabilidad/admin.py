from django.contrib import admin
from .models import MovimientoFinanciero


@admin.register(MovimientoFinanciero)
class MovimientoFinancieroAdmin(admin.ModelAdmin):
    list_display = ['tipo', 'categoria', 'monto', 'fecha', 'usuario']
    list_filter = ['tipo', 'categoria', 'fecha']
    search_fields = ['descripcion', 'referencia']
