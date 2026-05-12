from rest_framework import serializers
from .models import Venta, DetalleVenta, Pago


class DetalleVentaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    
    class Meta:
        model = DetalleVenta
        fields = ['id', 'venta', 'producto', 'producto_nombre', 'cantidad', 'precio_unitario', 'subtotal']
        read_only_fields = ['id', 'subtotal']


class PagoSerializer(serializers.ModelSerializer):
    metodo_display = serializers.CharField(source='get_metodo_display', read_only=True)
    
    class Meta:
        model = Pago
        fields = ['id', 'venta', 'metodo', 'metodo_display', 'monto', 'referencia', 'fecha_pago']


class VentaSerializer(serializers.ModelSerializer):
    vendedor_nombre = serializers.CharField(source='vendedor.nombre', read_only=True)
    cliente_nombre = serializers.CharField(source='cliente.nombre', read_only=True, allow_null=True)
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)
    detalles = DetalleVentaSerializer(many=True, read_only=True)
    pagos = PagoSerializer(many=True, read_only=True)
    
    class Meta:
        model = Venta
        fields = [
            'id', 'cliente', 'cliente_nombre', 'vendedor', 'vendedor_nombre',
            'subtotal', 'descuento', 'total', 'estado', 'estado_display',
            'notas', 'detalles', 'pagos', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'subtotal', 'total', 'created_at', 'updated_at']


class CrearVentaSerializer(serializers.Serializer):
    cliente_id = serializers.IntegerField(required=False, allow_null=True)
    descuento = serializers.DecimalField(max_digits=10, decimal_places=2, default=0)
    notas = serializers.CharField(required=False, allow_blank=True)
    detalles = serializers.ListField(child=serializers.DictField())
    pagos = serializers.ListField(child=serializers.DictField())
