from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Sum, Count
from datetime import datetime, timedelta, date
from django.utils import timezone
from .models import MovimientoFinanciero
from .serializers import MovimientoFinancieroSerializer


class MovimientoFinancieroViewSet(viewsets.ModelViewSet):
    queryset = MovimientoFinanciero.objects.all()
    serializer_class = MovimientoFinancieroSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = MovimientoFinanciero.objects.select_related('usuario').all()
        tipo = self.request.query_params.get('tipo', None)
        if tipo:
            queryset = queryset.filter(tipo=tipo)
        categoria = self.request.query_params.get('categoria', None)
        if categoria:
            queryset = queryset.filter(categoria=categoria)
        fecha_desde = self.request.query_params.get('fecha_desde', None)
        if fecha_desde:
            queryset = queryset.filter(fecha__gte=fecha_desde)
        fecha_hasta = self.request.query_params.get('fecha_hasta', None)
        if fecha_hasta:
            queryset = queryset.filter(fecha__lte=fecha_hasta)
        return queryset

    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)

    @action(detail=False, methods=['get'], url_path='balance')
    def balance(self, request):
        fecha_desde = request.query_params.get('fecha_desde')
        fecha_hasta = request.query_params.get('fecha_hasta')
        qs = MovimientoFinanciero.objects.all()
        if fecha_desde:
            qs = qs.filter(fecha__gte=fecha_desde)
        if fecha_hasta:
            qs = qs.filter(fecha__lte=fecha_hasta)
        ingresos = qs.filter(tipo='ingreso').aggregate(total=Sum('monto'))['total'] or 0
        egresos = qs.filter(tipo='egreso').aggregate(total=Sum('monto'))['total'] or 0
        return Response({'ingresos': float(ingresos), 'egresos': float(egresos), 'balance': float(ingresos - egresos)})

    @action(detail=False, methods=['get'], url_path='flujo-caja')
    def flujo_caja(self, request):
        hoy = date.today()
        inicio_mes = hoy.replace(day=1)
        movimientos = MovimientoFinanciero.objects.filter(fecha__gte=inicio_mes, fecha__lte=hoy)
        dias = {}
        for m in movimientos:
            fecha_str = m.fecha.isoformat()
            if fecha_str not in dias:
                dias[fecha_str] = {'fecha': fecha_str, 'ingresos': 0, 'egresos': 0}
            if m.tipo == 'ingreso':
                dias[fecha_str]['ingresos'] += float(m.monto)
            else:
                dias[fecha_str]['egresos'] += float(m.monto)
        resultado = []
        acumulado = 0
        for fecha_str in sorted(dias.keys()):
            d = dias[fecha_str]
            d['neto'] = d['ingresos'] - d['egresos']
            acumulado += d['neto']
            d['acumulado'] = acumulado
            resultado.append(d)
        return Response(resultado)

    @action(detail=False, methods=['get'], url_path='por-categoria')
    def por_categoria(self, request):
        fecha_desde = request.query_params.get('fecha_desde')
        fecha_hasta = request.query_params.get('fecha_hasta')
        qs = MovimientoFinanciero.objects.all()
        if fecha_desde:
            qs = qs.filter(fecha__gte=fecha_desde)
        if fecha_hasta:
            qs = qs.filter(fecha__lte=fecha_hasta)
        ingresos = qs.filter(tipo='ingreso').values('categoria').annotate(total=Sum('monto'), cantidad=Count('id')).order_by('-total')
        egresos = qs.filter(tipo='egreso').values('categoria').annotate(total=Sum('monto'), cantidad=Count('id')).order_by('-total')
        return Response({
            'ingresos_por_categoria': list(ingresos),
            'egresos_por_categoria': list(egresos),
        })

    @action(detail=False, methods=['get'], url_path='resumen-mensual')
    def resumen_mensual(self, request):
        hoy = date.today()
        resultado = []
        for i in range(5, -1, -1):
            mes_inicio = (hoy.replace(day=1) - timedelta(days=i*30)).replace(day=1)
            mes_fin = (mes_inicio + timedelta(days=32)).replace(day=1) - timedelta(days=1)
            qs = MovimientoFinanciero.objects.filter(fecha__gte=mes_inicio, fecha__lte=mes_fin)
            ingresos = qs.filter(tipo='ingreso').aggregate(total=Sum('monto'))['total'] or 0
            egresos = qs.filter(tipo='egreso').aggregate(total=Sum('monto'))['total'] or 0
            resultado.append({
                'mes': mes_inicio.strftime('%b %Y'),
                'ingresos': float(ingresos),
                'egresos': float(egresos),
                'ganancia': float(ingresos - egresos),
            })
        return Response(resultado)
