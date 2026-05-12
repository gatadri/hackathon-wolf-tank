from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from .models import Categoria, Producto, MovimientoInventario, Receta, RecetaDetalle
from .serializers import (
    CategoriaSerializer, ProductoSerializer, MovimientoInventarioSerializer,
    RecetaSerializer, RecetaDetalleSerializer
)


class CategoriaViewSet(viewsets.ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    permission_classes = [IsAuthenticated]


class ProductoViewSet(viewsets.ModelViewSet):
    queryset = Producto.objects.all()
    serializer_class = ProductoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Producto.objects.select_related('categoria').all()
        
        # Búsqueda
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(codigo__icontains=search) |
                Q(nombre__icontains=search)
            )
        
        # Filtros
        categoria = self.request.query_params.get('categoria', None)
        if categoria:
            queryset = queryset.filter(categoria_id=categoria)
        
        tipo = self.request.query_params.get('tipo', None)
        if tipo:
            queryset = queryset.filter(categoria__tipo=tipo)
        
        stock_bajo = self.request.query_params.get('stock_bajo', None)
        if stock_bajo == 'true':
            queryset = [p for p in queryset if p.stock_bajo]
        
        activo = self.request.query_params.get('activo', None)
        if activo is not None:
            queryset = queryset.filter(activo=activo.lower() == 'true')
        
        return queryset
    
    @action(detail=False, methods=['get'])
    def stock_bajo(self, request):
        """Obtener productos con stock bajo"""
        productos = [p for p in Producto.objects.all() if p.stock_bajo]
        serializer = self.get_serializer(productos, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def ajustar_stock(self, request, pk=None):
        """Ajustar stock de un producto"""
        producto = self.get_object()
        cantidad = request.data.get('cantidad')
        motivo = request.data.get('motivo', 'Ajuste manual')
        
        if cantidad is None:
            return Response(
                {'error': 'Cantidad es requerida'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            cantidad = float(cantidad)
        except ValueError:
            return Response(
                {'error': 'Cantidad debe ser un número'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        stock_anterior = producto.stock_actual
        producto.stock_actual += cantidad
        
        if producto.stock_actual < 0:
            return Response(
                {'error': 'El stock no puede ser negativo'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        producto.save()
        
        # Registrar movimiento
        MovimientoInventario.objects.create(
            producto=producto,
            tipo='ajuste',
            cantidad=abs(cantidad),
            stock_anterior=stock_anterior,
            stock_nuevo=producto.stock_actual,
            motivo=motivo,
            usuario=request.user
        )
        
        return Response(ProductoSerializer(producto).data)


class MovimientoInventarioViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = MovimientoInventario.objects.all()
    serializer_class = MovimientoInventarioSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = MovimientoInventario.objects.select_related(
            'producto', 'usuario'
        ).all()
        
        # Filtros
        producto = self.request.query_params.get('producto', None)
        if producto:
            queryset = queryset.filter(producto_id=producto)
        
        tipo = self.request.query_params.get('tipo', None)
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        
        return queryset


class RecetaViewSet(viewsets.ModelViewSet):
    queryset = Receta.objects.all()
    serializer_class = RecetaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Receta.objects.prefetch_related('detalles__producto_material').all()
    
    @action(detail=True, methods=['post'])
    def verificar_disponibilidad(self, request, pk=None):
        """Verificar disponibilidad de materiales para producir"""
        receta = self.get_object()
        cantidad = request.data.get('cantidad', 1)
        
        try:
            cantidad = int(cantidad)
        except ValueError:
            return Response(
                {'error': 'Cantidad debe ser un número entero'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        faltantes = receta.verificar_disponibilidad(cantidad)
        
        return Response({
            'puede_producir': len(faltantes) == 0,
            'faltantes': faltantes
        })


class RecetaDetalleViewSet(viewsets.ModelViewSet):
    queryset = RecetaDetalle.objects.all()
    serializer_class = RecetaDetalleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = RecetaDetalle.objects.select_related(
            'receta', 'producto_material'
        ).all()
        
        receta = self.request.query_params.get('receta', None)
        if receta:
            queryset = queryset.filter(receta_id=receta)
        
        return queryset
