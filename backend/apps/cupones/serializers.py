from rest_framework import serializers
from .models import Cupon


class CuponSerializer(serializers.ModelSerializer):
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True)
    es_valido = serializers.SerializerMethodField()
    
    class Meta:
        model = Cupon
        fields = [
            'id', 'codigo', 'cliente', 'cliente_nombre', 'descuento',
            'fecha_expiracion', 'usado', 'fecha_uso', 'venta_origen',
            'venta_uso', 'created_at', 'es_valido'
        ]
        read_only_fields = ['id', 'codigo', 'usado', 'fecha_uso', 'created_at']
    
    def get_es_valido(self, obj):
        valido, mensaje = obj.es_valido()
        return {'valido': valido, 'mensaje': mensaje}
