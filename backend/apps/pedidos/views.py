from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Pedido, FechaEspecial
from .serializers import PedidoSerializer, FechaEspecialSerializer


class PedidoViewSet(viewsets.ModelViewSet):
    queryset = Pedido.objects.all()
    serializer_class = PedidoSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Pedido.objects.select_related('cliente', 'usuario_registro').all()
        
        estado = self.request.query_params.get('estado', None)
        if estado:
            queryset = queryset.filter(estado=estado)
        
        fecha = self.request.query_params.get('fecha', None)
        if fecha:
            queryset = queryset.filter(fecha_entrega=fecha)
        
        return queryset

    def perform_create(self, serializer):
        serializer.save(usuario_registro=self.request.user)
    
    @action(detail=False, methods=['get'])
    def proximos(self, request):
        """Obtener pedidos próximos"""
        pedidos = [p for p in Pedido.objects.all() if p.es_proximo]
        serializer = self.get_serializer(pedidos, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def marcar_entregado(self, request, pk=None):
        """Marcar pedido como entregado y generar venta"""
        pedido = self.get_object()
        if pedido.estado == 'entregado':
            return Response({'error': 'Pedido ya entregado'}, status=400)

        from apps.ventas.models import Venta
        from apps.contabilidad.models import MovimientoFinanciero

        # Crear venta asociada
        venta = Venta.objects.create(
            cliente=pedido.cliente,
            vendedor=request.user,
            subtotal=pedido.total,
            total=pedido.total,
            estado='completado',
            notas=f'Pedido #{pedido.id}: {pedido.descripcion}',
        )

        # Registrar movimiento financiero
        MovimientoFinanciero.objects.create(
            tipo='ingreso',
            categoria='venta',
            monto=pedido.total,
            descripcion=f'Venta de pedido #{pedido.id}',
            referencia=str(venta.id),
            usuario=request.user,
        )

        pedido.estado = 'entregado'
        pedido.save()

        return Response(PedidoSerializer(pedido).data)


class FechaEspecialViewSet(viewsets.ModelViewSet):
    queryset = FechaEspecial.objects.all()
    serializer_class = FechaEspecialSerializer
    permission_classes = [IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def proximas(self, request):
        """Obtener fechas especiales próximas"""
        fechas = [f for f in FechaEspecial.objects.filter(activo=True) if f.es_proxima]
        serializer = self.get_serializer(fechas, many=True)
        return Response(serializer.data)
