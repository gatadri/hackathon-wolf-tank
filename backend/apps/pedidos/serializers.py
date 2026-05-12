from rest_framework import serializers
from .models import Pedido, FechaEspecial


class PedidoSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    saldo_pendiente = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    es_proximo = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = Pedido
        fields = [
            'id', 'cliente', 'cliente_nombre', 'fecha_entrega', 'hora_entrega',
            'estado', 'estado_display', 'descripcion', 'direccion_entrega', 'notas',
            'adelanto', 'total', 'saldo_pendiente', 'usuario_registro',
            'es_proximo', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FechaEspecialSerializer(serializers.ModelSerializer):
    dias_hasta_fecha = serializers.IntegerField(read_only=True)
    es_proxima = serializers.BooleanField(read_only=True)
    
    class Meta:
        model = FechaEspecial
        fields = ['id', 'nombre', 'fecha', 'descripcion', 'color', 'activo', 'dias_hasta_fecha', 'es_proxima']
