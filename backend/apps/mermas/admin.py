from django.contrib import admin
from .models import Merma


@admin.register(Merma)
class MermaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'cantidad', 'motivo', 'costo_estimado', 'usuario', 'fecha']
    list_filter = ['motivo', 'fecha']
    search_fields = ['producto__nombre', 'descripcion']
