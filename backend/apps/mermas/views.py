from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count
from .models import Merma
from .serializers import MermaSerializer


class MermaViewSet(viewsets.ModelViewSet):
    queryset = Merma.objects.all()
    serializer_class = MermaSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Merma.objects.select_related('producto', 'usuario').all()
        
        producto = self.request.query_params.get('producto', None)
        if producto:
            queryset = queryset.filter(producto_id=producto)
        
        motivo = self.request.query_params.get('motivo', None)
        if motivo:
            queryset = queryset.filter(motivo=motivo)
        
        return queryset
    
    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)
    
    @action(detail=False, methods=['get'])
    def estadisticas(self, request):
        """Obtener estadísticas de mermas"""
        from datetime import datetime, timedelta
        
        # Mermas del mes actual
        hoy = datetime.now()
        inicio_mes = hoy.replace(day=1)
        
        mermas_mes = Merma.objects.filter(fecha__gte=inicio_mes)
        
        total_mermas = mermas_mes.count()
        costo_total = mermas_mes.aggregate(total=Sum('costo_estimado'))['total'] or 0
        
        # Productos con más mermas
        productos_mermas = mermas_mes.values(
            'producto__nombre'
        ).annotate(
            total=Sum('cantidad'),
            costo=Sum('costo_estimado')
        ).order_by('-total')[:5]
        
        return Response({
            'total_mermas': total_mermas,
            'costo_total': costo_total,
            'productos_mas_mermas': list(productos_mermas)
        })
