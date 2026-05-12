from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Q
from datetime import datetime, timedelta
from apps.ventas.models import Venta, DetalleVenta
from apps.clientes.models import Cliente
from apps.inventario.models import Producto
from apps.mermas.models import Merma


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_ventas(request):
    """Reporte de ventas por fecha"""
    fecha_desde = request.query_params.get('fecha_desde')
    fecha_hasta = request.query_params.get('fecha_hasta')
    
    ventas = Venta.objects.filter(estado='completado')
    
    if fecha_desde:
        ventas = ventas.filter(created_at__gte=fecha_desde)
    if fecha_hasta:
        ventas = ventas.filter(created_at__lte=fecha_hasta)
    
    total_ventas = ventas.count()
    monto_total = ventas.aggregate(total=Sum('total'))['total'] or 0
    
    # Ventas por día
    ventas_por_dia = ventas.extra(
        select={'dia': 'DATE(created_at)'}
    ).values('dia').annotate(
        total=Sum('total'),
        cantidad=Count('id')
    ).order_by('dia')
    
    return Response({
        'total_ventas': total_ventas,
        'monto_total': monto_total,
        'ventas_por_dia': list(ventas_por_dia)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_productos_mas_vendidos(request):
    """Reporte de productos más vendidos"""
    fecha_desde = request.query_params.get('fecha_desde')
    fecha_hasta = request.query_params.get('fecha_hasta')
    
    detalles = DetalleVenta.objects.filter(venta__estado='completado')
    
    if fecha_desde:
        detalles = detalles.filter(venta__created_at__gte=fecha_desde)
    if fecha_hasta:
        detalles = detalles.filter(venta__created_at__lte=fecha_hasta)
    
    productos = detalles.values(
        'producto__nombre'
    ).annotate(
        cantidad_vendida=Sum('cantidad'),
        total_ventas=Sum('subtotal')
    ).order_by('-cantidad_vendida')[:10]
    
    return Response(list(productos))


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_clientes_frecuentes(request):
    """Reporte de clientes frecuentes"""
    clientes = Cliente.objects.annotate(
        total_compras=Count('ventas', filter=Q(ventas__estado='completado')),
        total_gastado=Sum('ventas__total', filter=Q(ventas__estado='completado'))
    ).filter(total_compras__gt=0).order_by('-total_compras')[:20]
    
    data = [{
        'id': c.id,
        'nombre': c.nombre,
        'telefono': c.telefono,
        'total_compras': c.total_compras,
        'total_gastado': c.total_gastado or 0
    } for c in clientes]
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_stock_bajo(request):
    """Reporte de productos con stock bajo"""
    productos = [p for p in Producto.objects.filter(activo=True) if p.stock_bajo]
    
    data = [{
        'id': p.id,
        'codigo': p.codigo,
        'nombre': p.nombre,
        'stock_actual': float(p.stock_actual),
        'stock_minimo': float(p.stock_minimo),
        'categoria': p.categoria.nombre
    } for p in productos]
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_mermas(request):
    """Reporte de mermas"""
    fecha_desde = request.query_params.get('fecha_desde')
    fecha_hasta = request.query_params.get('fecha_hasta')
    
    mermas = Merma.objects.all()
    
    if fecha_desde:
        mermas = mermas.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        mermas = mermas.filter(fecha__lte=fecha_hasta)
    
    total_mermas = mermas.count()
    costo_total = mermas.aggregate(total=Sum('costo_estimado'))['total'] or 0
    
    # Mermas por producto
    mermas_por_producto = mermas.values(
        'producto__nombre'
    ).annotate(
        cantidad_total=Sum('cantidad'),
        costo_total=Sum('costo_estimado')
    ).order_by('-costo_total')[:10]
    
    return Response({
        'total_mermas': total_mermas,
        'costo_total': costo_total,
        'mermas_por_producto': list(mermas_por_producto)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def reporte_ganancias(request):
    """Reporte de ganancias"""
    fecha_desde = request.query_params.get('fecha_desde')
    fecha_hasta = request.query_params.get('fecha_hasta')
    
    from apps.contabilidad.models import MovimientoFinanciero
    
    movimientos = MovimientoFinanciero.objects.all()
    
    if fecha_desde:
        movimientos = movimientos.filter(fecha__gte=fecha_desde)
    if fecha_hasta:
        movimientos = movimientos.filter(fecha__lte=fecha_hasta)
    
    ingresos = movimientos.filter(tipo='ingreso').aggregate(total=Sum('monto'))['total'] or 0
    egresos = movimientos.filter(tipo='egreso').aggregate(total=Sum('monto'))['total'] or 0
    ganancia = ingresos - egresos
    
    return Response({
        'ingresos': ingresos,
        'egresos': egresos,
        'ganancia': ganancia
    })
