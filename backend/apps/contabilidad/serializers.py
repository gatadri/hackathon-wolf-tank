from rest_framework import serializers
from .models import MovimientoFinanciero


class MovimientoFinancieroSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    
    class Meta:
        model = MovimientoFinanciero
        fields = [
            'id', 'tipo', 'tipo_display', 'categoria', 'monto', 'descripcion',
            'fecha', 'referencia', 'usuario', 'usuario_nombre', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
