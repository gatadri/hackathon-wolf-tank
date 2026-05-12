from rest_framework import serializers
from .models import Cliente, ClienteFechaImportante


class ClienteFechaImportanteSerializer(serializers.ModelSerializer):
    tipo_fecha_display = serializers.CharField(source='get_tipo_fecha_display', read_only=True)
    dias_hasta_fecha = serializers.IntegerField(read_only=True)
    es_proximo = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = ClienteFechaImportante
        fields = [
            'id', 'cliente', 'tipo_fecha', 'tipo_fecha_display', 
            'fecha', 'descripcion', 'recordatorio_activo',
            'dias_hasta_fecha', 'es_proximo', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class ClienteSerializer(serializers.ModelSerializer):
    fechas_importantes = ClienteFechaImportanteSerializer(many=True, read_only=True)
    total_compras = serializers.IntegerField(read_only=True)
    total_gastado = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    es_frecuente = serializers.BooleanField(read_only=True)
    es_vip = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Cliente
        fields = [
            'id', 'nombre', 'telefono', 'email', 'direccion', 'notas',
            'created_at', 'updated_at', 'fechas_importantes',
            'total_compras', 'total_gastado', 'es_frecuente', 'es_vip'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ClienteRapidoSerializer(serializers.ModelSerializer):
    """Serializer para registro rápido de clientes (solo nombre y teléfono)"""
    
    class Meta:
        model = Cliente
        fields = ['id', 'nombre', 'telefono']
        read_only_fields = ['id']
