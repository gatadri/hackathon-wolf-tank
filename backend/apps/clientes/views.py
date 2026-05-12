from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q, Count, Sum
from .models import Cliente, ClienteFechaImportante
from .serializers import (
    ClienteSerializer, ClienteRapidoSerializer, ClienteFechaImportanteSerializer
)


class ClienteViewSet(viewsets.ModelViewSet):
    """ViewSet para gestión de clientes"""
    queryset = Cliente.objects.all()
    serializer_class = ClienteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Cliente.objects.prefetch_related('fechas_importantes').all()
        
        # Búsqueda
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                Q(nombre__icontains=search) |
                Q(telefono__icontains=search) |
                Q(email__icontains=search)
            )
        
        # Filtros
        tipo = self.request.query_params.get('tipo', None)
        if tipo == 'frecuentes':
            # Clientes con más de 5 compras
            from apps.ventas.models import Venta
            clientes_frecuentes = Venta.objects.filter(
                estado='completado'
            ).values('cliente').annotate(
                total=Count('id')
            ).filter(total__gte=5).values_list('cliente', flat=True)
            queryset = queryset.filter(id__in=clientes_frecuentes)
        
        elif tipo == 'vip':
            # Clientes con más de 10 compras o más de 1000 gastado
            from apps.ventas.models import Venta
            clientes_vip = Venta.objects.filter(
                estado='completado'
            ).values('cliente').annotate(
                total_compras=Count('id'),
                total_gastado=Sum('total')
            ).filter(
                Q(total_compras__gte=10) | Q(total_gastado__gte=1000)
            ).values_list('cliente', flat=True)
            queryset = queryset.filter(id__in=clientes_vip)
        
        elif tipo == 'inactivos':
            # Clientes sin compras en los últimos 90 días
            from apps.ventas.models import Venta
            from datetime import timedelta
            from django.utils import timezone
            fecha_limite = timezone.now() - timedelta(days=90)
            clientes_activos = Venta.objects.filter(
                created_at__gte=fecha_limite
            ).values_list('cliente', flat=True).distinct()
            queryset = queryset.exclude(id__in=clientes_activos)
        
        return queryset
    
    @action(detail=False, methods=['post'])
    def registro_rapido(self, request):
        """Registro rápido de cliente (solo nombre y teléfono)"""
        serializer = ClienteRapidoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def historial(self, request, pk=None):
        """Obtener historial de compras del cliente"""
        cliente = self.get_object()
        from apps.ventas.models import Venta
        from apps.ventas.serializers import VentaSerializer
        
        ventas = Venta.objects.filter(cliente=cliente).order_by('-created_at')
        serializer = VentaSerializer(ventas, many=True)
        
        return Response({
            'cliente': ClienteSerializer(cliente).data,
            'historial': serializer.data
        })
    
    @action(detail=False, methods=['get'])
    def proximos_eventos(self, request):
        """Obtener clientes con fechas importantes próximas"""
        fechas_proximas = ClienteFechaImportante.objects.filter(
            recordatorio_activo=True
        ).select_related('cliente')
        
        # Filtrar fechas próximas (dentro de 30 días)
        fechas_filtradas = [f for f in fechas_proximas if f.es_proximo]
        
        serializer = ClienteFechaImportanteSerializer(fechas_filtradas, many=True)
        return Response(serializer.data)


class ClienteFechaImportanteViewSet(viewsets.ModelViewSet):
    """ViewSet para fechas importantes de clientes"""
    queryset = ClienteFechaImportante.objects.all()
    serializer_class = ClienteFechaImportanteSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = ClienteFechaImportante.objects.select_related('cliente').all()
        
        # Filtrar por cliente
        cliente_id = self.request.query_params.get('cliente', None)
        if cliente_id:
            queryset = queryset.filter(cliente_id=cliente_id)
        
        # Filtrar por tipo
        tipo = self.request.query_params.get('tipo', None)
        if tipo:
            queryset = queryset.filter(tipo_fecha=tipo)
        
        return queryset
