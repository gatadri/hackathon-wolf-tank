from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Proveedor, Compra, DetalleCompra
from .serializers import ProveedorSerializer, CompraSerializer, DetalleCompraSerializer


class ProveedorViewSet(viewsets.ModelViewSet):
    queryset = Proveedor.objects.all()
    serializer_class = ProveedorSerializer
    permission_classes = [IsAuthenticated]


class CompraViewSet(viewsets.ModelViewSet):
    queryset = Compra.objects.all()
    serializer_class = CompraSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Compra.objects.select_related('proveedor', 'usuario').prefetch_related('detalles').all()
    
    def perform_create(self, serializer):
        serializer.save(usuario=self.request.user)


class DetalleCompraViewSet(viewsets.ModelViewSet):
    queryset = DetalleCompra.objects.all()
    serializer_class = DetalleCompraSerializer
    permission_classes = [IsAuthenticated]
