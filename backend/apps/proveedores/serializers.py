from rest_framework import serializers
from .models import Proveedor, Compra, DetalleCompra


class ProveedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Proveedor
        fields = ['id', 'nombre', 'telefono', 'email', 'direccion', 'contacto', 'notas', 'activo', 'created_at']


class DetalleCompraSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    
    class Meta:
        model = DetalleCompra
        fields = ['id', 'compra', 'producto', 'producto_nombre', 'cantidad', 'costo', 'subtotal']
        read_only_fields = ['id', 'subtotal']


class CompraSerializer(serializers.ModelSerializer):
    proveedor_nombre = serializers.CharField(source='proveedor.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    detalles = DetalleCompraSerializer(many=True, read_only=True)
    
    class Meta:
        model = Compra
        fields = ['id', 'proveedor', 'proveedor_nombre', 'fecha', 'total', 'notas', 'usuario', 'usuario_nombre', 'detalles', 'created_at']
        read_only_fields = ['id', 'created_at']
