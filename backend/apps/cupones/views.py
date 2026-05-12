from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from datetime import timedelta
from django.utils import timezone
from .models import Cupon
from .serializers import CuponSerializer


class CuponViewSet(viewsets.ModelViewSet):
    queryset = Cupon.objects.all()
    serializer_class = CuponSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = Cupon.objects.select_related('cliente', 'venta_origen', 'venta_uso').all()
        cliente = self.request.query_params.get('cliente', None)
        if cliente:
            queryset = queryset.filter(cliente_id=cliente)
        usado = self.request.query_params.get('usado', None)
        if usado is not None:
            queryset = queryset.filter(usado=usado.lower() == 'true')
        return queryset

    def create(self, request, *args, **kwargs):
        """Generar cupon manual con monto y expiracion configurables"""
        cliente_id = request.data.get('cliente')
        descuento = request.data.get('descuento')
        dias_expiracion = request.data.get('dias_expiracion', 90)

        if not cliente_id or not descuento:
            return Response({'error': 'cliente y descuento son requeridos'}, status=400)

        from apps.clientes.models import Cliente
        try:
            cliente = Cliente.objects.get(id=cliente_id)
        except Cliente.DoesNotExist:
            return Response({'error': 'Cliente no encontrado'}, status=404)

        cupon = Cupon.objects.create(
            codigo=Cupon.generar_codigo(),
            cliente=cliente,
            descuento=descuento,
            fecha_expiracion=timezone.now().date() + timedelta(days=int(dias_expiracion)),
        )
        return Response(CuponSerializer(cupon).data, status=201)

    @action(detail=False, methods=['post'])
    def validar(self, request):
        codigo = request.data.get('codigo')
        if not codigo:
            return Response({'error': 'Codigo requerido'}, status=400)
        try:
            cupon = Cupon.objects.select_related('cliente').get(codigo=codigo)
            valido, mensaje = cupon.es_valido()
            return Response({
                'valido': valido,
                'mensaje': mensaje,
                'cupon': CuponSerializer(cupon).data if valido else None
            })
        except Cupon.DoesNotExist:
            return Response({'valido': False, 'mensaje': 'Cupon no encontrado'})
