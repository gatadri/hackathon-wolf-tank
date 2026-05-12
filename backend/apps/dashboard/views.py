from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count
from datetime import datetime, timedelta
from django.utils import timezone
from apps.ventas.models import Venta
from apps.clientes.models import Cliente
from apps.inventario.models import Producto
from apps.pedidos.models import Pedido


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_principal(request):
    """Endpoint principal del dashboard con todas las métricas"""
    hoy = timezone.now().date()
    inicio_mes = hoy.replace(day=1)
    inicio_dia = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
    
    # Ventas del día
    ventas_dia = Venta.objects.filter(
        estado='completado',
        created_at__gte=inicio_dia
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Ventas del mes
    ventas_mes = Venta.objects.filter(
        estado='completado',
        created_at__gte=inicio_mes
    ).aggregate(total=Sum('total'))['total'] or 0
    
    # Pedidos pendientes
    pedidos_pendientes = Pedido.objects.filter(
        estado__in=['pendiente', 'preparacion']
    ).count()
    
    # Productos con stock bajo
    productos_stock_bajo = len([p for p in Producto.objects.filter(activo=True) if p.stock_bajo])
    
    # Clientes nuevos del mes
    clientes_nuevos = Cliente.objects.filter(
        created_at__gte=inicio_mes
    ).count()
    
    # Ganancias del mes
    from apps.contabilidad.models import MovimientoFinanciero
    ingresos_mes = MovimientoFinanciero.objects.filter(
        tipo='ingreso',
        fecha__gte=inicio_mes
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    egresos_mes = MovimientoFinanciero.objects.filter(
        tipo='egreso',
        fecha__gte=inicio_mes
    ).aggregate(total=Sum('monto'))['total'] or 0
    
    ganancias_mes = ingresos_mes - egresos_mes
    
    # Ventas por mes (últimos 6 meses)
    ventas_por_mes = []
    for i in range(5, -1, -1):
        mes = (hoy.replace(day=1) - timedelta(days=i*30)).replace(day=1)
        mes_siguiente = (mes + timedelta(days=32)).replace(day=1)
        
        total = Venta.objects.filter(
            estado='completado',
            created_at__gte=mes,
            created_at__lt=mes_siguiente
        ).aggregate(total=Sum('total'))['total'] or 0
        
        ventas_por_mes.append({
            'mes': mes.strftime('%B'),
            'total': float(total)
        })
    
    # Productos más vendidos
    from apps.ventas.models import DetalleVenta
    productos_mas_vendidos = DetalleVenta.objects.filter(
        venta__estado='completado',
        venta__created_at__gte=inicio_mes
    ).values(
        'producto__nombre'
    ).annotate(
        cantidad=Sum('cantidad')
    ).order_by('-cantidad')[:5]
    
    # Categorías más vendidas
    categorias_mas_vendidas = DetalleVenta.objects.filter(
        venta__estado='completado',
        venta__created_at__gte=inicio_mes
    ).values(
        'producto__categoria__nombre'
    ).annotate(
        cantidad=Sum('cantidad'),
        total=Sum('subtotal')
    ).order_by('-total')[:5]
    
    # Pedidos próximos (próximos 3 días)
    fecha_limite = hoy + timedelta(days=3)
    pedidos_proximos = Pedido.objects.filter(
        fecha_entrega__gte=hoy,
        fecha_entrega__lte=fecha_limite,
        estado__in=['pendiente', 'preparacion']
    ).count()
    
    # Fechas especiales próximas
    from apps.pedidos.models import FechaEspecial
    fechas_especiales = [
        {
            'nombre': f.nombre,
            'fecha': f.fecha,
            'dias_hasta': f.dias_hasta_fecha
        }
        for f in FechaEspecial.objects.filter(activo=True)
        if f.es_proxima
    ]
    
    return Response({
        'kpis': {
            'ventas_dia': float(ventas_dia),
            'ventas_mes': float(ventas_mes),
            'pedidos_pendientes': pedidos_pendientes,
            'productos_stock_bajo': productos_stock_bajo,
            'clientes_nuevos': clientes_nuevos,
            'ganancias_mes': float(ganancias_mes)
        },
        'graficos': {
            'ventas_por_mes': ventas_por_mes,
            'productos_mas_vendidos': list(productos_mas_vendidos),
            'categorias_mas_vendidas': list(categorias_mas_vendidas),
            'ingresos_vs_egresos': {
                'ingresos': float(ingresos_mes),
                'egresos': float(egresos_mes)
            }
        },
        'alertas': {
            'stock_bajo': productos_stock_bajo,
            'pedidos_proximos': pedidos_proximos,
            'fechas_especiales': fechas_especiales
        }
    })
