from rest_framework import serializers
from .models import Merma


class MermaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    motivo_display = serializers.CharField(source='get_motivo_display', read_only=True)
    
    class Meta:
        model = Merma
        fields = [
            'id', 'producto', 'producto_nombre', 'cantidad', 'motivo', 'motivo_display',
            'descripcion', 'costo_estimado', 'usuario', 'usuario_nombre',
            'fecha', 'created_at'
        ]
        read_only_fields = ['id', 'costo_estimado', 'created_at']
