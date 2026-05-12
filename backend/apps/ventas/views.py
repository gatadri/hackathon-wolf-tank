from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db import transaction
from .models import Venta, DetalleVenta, Pago
from .serializers import VentaSerializer, DetalleVentaSerializer, PagoSerializer, CrearVentaSerializer


class VentaViewSet(viewsets.ModelViewSet):
    queryset = Venta.objects.all()
    serializer_class = VentaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Venta.objects.select_related('cliente', 'vendedor').prefetch_related('detalles', 'pagos').all()
        
        # Filtros
        estado = self.request.query_params.get('estado', None)
        if estado:
            queryset = queryset.filter(estado=estado)
        
        cliente = self.request.query_params.get('cliente', None)
        if cliente:
            queryset = queryset.filter(cliente_id=cliente)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def crear_venta_rapida(self, request):
        """Crear venta rápida con detalles y pagos"""
        serializer = CrearVentaSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        data = serializer.validated_data
        
        try:
            with transaction.atomic():
                # Crear venta
                venta = Venta.objects.create(
                    cliente_id=data.get('cliente_id'),
                    vendedor=request.user,
                    descuento=data.get('descuento', 0),
                    notas=data.get('notas', '')
                )
                
                # Crear detalles
                for detalle_data in data['detalles']:
                    DetalleVenta.objects.create(
                        venta=venta,
                        producto_id=detalle_data['producto_id'],
                        cantidad=detalle_data['cantidad'],
                        precio_unitario=detalle_data['precio_unitario']
                    )
                
                # Calcular totales
                venta.calcular_totales()
                
                # Crear pagos
                for pago_data in data['pagos']:
                    Pago.objects.create(
                        venta=venta,
                        metodo=pago_data['metodo'],
                        monto=pago_data['monto'],
                        referencia=pago_data.get('referencia', '')
                    )
                
                # Procesar venta (descontar inventario, generar cupón)
                venta.procesar_venta()
                
                return Response(
                    VentaSerializer(venta).data,
                    status=status.HTTP_201_CREATED
                )
        
        except Exception as e:
            return Response(
                {'error': str(e)},
                status=status.HTTP_400_BAD_REQUEST
            )
    
    @action(detail=True, methods=['post'])
    def cancelar(self, request, pk=None):
        """Cancelar una venta"""
        venta = self.get_object()
        
        if venta.estado == 'cancelado':
            return Response(
                {'error': 'La venta ya está cancelada'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        venta.estado = 'cancelado'
        venta.save()
        
        return Response(VentaSerializer(venta).data)


class DetalleVentaViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DetalleVenta.objects.all()
    serializer_class = DetalleVentaSerializer
    permission_classes = [IsAuthenticated]


class PagoViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Pago.objects.all()
    serializer_class = PagoSerializer
    permission_classes = [IsAuthenticated]
