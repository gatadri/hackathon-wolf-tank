from django.contrib import admin
from .models import Cliente, ClienteFechaImportante


class ClienteFechaImportanteInline(admin.TabularInline):
    model = ClienteFechaImportante
    extra = 1


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = ['nombre', 'telefono', 'email', 'created_at']
    search_fields = ['nombre', 'telefono', 'email']
    list_filter = ['created_at']
    inlines = [ClienteFechaImportanteInline]


@admin.register(ClienteFechaImportante)
class ClienteFechaImportanteAdmin(admin.ModelAdmin):
    list_display = ['cliente', 'tipo_fecha', 'fecha', 'recordatorio_activo']
    list_filter = ['tipo_fecha', 'recordatorio_activo']
    search_fields = ['cliente__nombre', 'descripcion']
