from rest_framework import serializers
from .models import Categoria, Producto, MovimientoInventario, Receta, RecetaDetalle


class CategoriaSerializer(serializers.ModelSerializer):
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    
    class Meta:
        model = Categoria
        fields = ['id', 'nombre', 'tipo', 'tipo_display', 'descripcion']


class ProductoSerializer(serializers.ModelSerializer):
    categoria_nombre = serializers.CharField(source='categoria.nombre', read_only=True)
    unidad_display = serializers.CharField(source='get_unidad_display', read_only=True)
    stock_bajo = serializers.BooleanField(read_only=True)
    valor_inventario = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Producto
        fields = [
            'id', 'codigo', 'nombre', 'descripcion', 'categoria', 'categoria_nombre',
            'stock_actual', 'stock_minimo', 'unidad', 'unidad_display',
            'perecible', 'dias_vida_util', 'precio_compra', 'precio_venta',
            'tiene_receta', 'activo', 'imagen', 'stock_bajo', 'valor_inventario',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class MovimientoInventarioSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    usuario_nombre = serializers.CharField(source='usuario.nombre', read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    
    class Meta:
        model = MovimientoInventario
        fields = [
            'id', 'producto', 'producto_nombre', 'tipo', 'tipo_display',
            'cantidad', 'stock_anterior', 'stock_nuevo', 'motivo', 'referencia',
            'usuario', 'usuario_nombre', 'fecha_movimiento', 'created_at'
        ]
        read_only_fields = ['id', 'stock_anterior', 'stock_nuevo', 'created_at']


class RecetaDetalleSerializer(serializers.ModelSerializer):
    material_nombre = serializers.CharField(source='producto_material.nombre', read_only=True)
    material_unidad = serializers.CharField(source='producto_material.get_unidad_display', read_only=True)
    costo_linea = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = RecetaDetalle
        fields = [
            'id', 'receta', 'producto_material', 'material_nombre', 
            'material_unidad', 'cantidad', 'costo_linea'
        ]


class RecetaSerializer(serializers.ModelSerializer):
    producto_nombre = serializers.CharField(source='producto.nombre', read_only=True)
    detalles = RecetaDetalleSerializer(many=True, read_only=True)
    costo_total = serializers.DecimalField(max_digits=10, decimal_places=2, read_only=True)
    
    class Meta:
        model = Receta
        fields = [
            'id', 'producto', 'producto_nombre', 'nombre', 'descripcion',
            'activo', 'detalles', 'costo_total', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
