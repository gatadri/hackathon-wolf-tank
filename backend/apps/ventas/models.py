from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError
from decimal import Decimal


class Venta(models.Model):
    """Modelo para ventas"""
    
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('completado', 'Completado'),
        ('cancelado', 'Cancelado'),
    ]
    
    cliente = models.ForeignKey(
        'clientes.Cliente',
        on_delete=models.PROTECT,
        related_name='ventas',
        null=True,
        blank=True
    )
    vendedor = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='ventas'
    )
    
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    notas = models.TextField(blank=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'ventas'
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Venta #{self.id} - {self.total}"
    
    def calcular_totales(self):
        """Calcula los totales de la venta"""
        self.subtotal = sum(detalle.subtotal for detalle in self.detalles.all())
        self.total = self.subtotal - self.descuento
        self.save()
    
    def procesar_venta(self):
        """Procesa la venta: descuenta inventario y genera cupón"""
        if self.estado != 'pendiente':
            raise ValidationError('Solo se pueden procesar ventas pendientes')
        
        # Descontar inventario
        for detalle in self.detalles.all():
            producto = detalle.producto
            
            # Si el producto tiene receta, descontar materiales
            if producto.tiene_receta and hasattr(producto, 'receta'):
                receta = producto.receta
                for receta_detalle in receta.detalles.all():
                    material = receta_detalle.producto_material
                    cantidad_necesaria = receta_detalle.cantidad * detalle.cantidad
                    
                    if material.stock_actual < cantidad_necesaria:
                        raise ValidationError(
                            f'Stock insuficiente de {material.nombre}'
                        )
                    
                    # Descontar material
                    stock_anterior = material.stock_actual
                    material.stock_actual -= cantidad_necesaria
                    material.save()
                    
                    # Registrar movimiento
                    from apps.inventario.models import MovimientoInventario
                    MovimientoInventario.objects.create(
                        producto=material,
                        tipo='salida',
                        cantidad=cantidad_necesaria,
                        stock_anterior=stock_anterior,
                        stock_nuevo=material.stock_actual,
                        motivo=f'Venta #{self.id}',
                        referencia=str(self.id),
                        usuario=self.vendedor
                    )
            else:
                # Descontar producto directamente
                if producto.stock_actual < detalle.cantidad:
                    raise ValidationError(
                        f'Stock insuficiente de {producto.nombre}'
                    )
                
                stock_anterior = producto.stock_actual
                producto.stock_actual -= detalle.cantidad
                producto.save()
                
                # Registrar movimiento
                from apps.inventario.models import MovimientoInventario
                MovimientoInventario.objects.create(
                    producto=producto,
                    tipo='salida',
                    cantidad=detalle.cantidad,
                    stock_anterior=stock_anterior,
                    stock_nuevo=producto.stock_actual,
                    motivo=f'Venta #{self.id}',
                    referencia=str(self.id),
                    usuario=self.vendedor
                )
        
        # Generar cupón si hay cliente
        if self.cliente:
            from apps.cupones.models import Cupon
            Cupon.generar_cupon_fidelidad(self.cliente, self)
        
        self.estado = 'completado'
        self.save()


class DetalleVenta(models.Model):
    """Modelo para detalles de venta"""
    
    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    producto = models.ForeignKey(
        'inventario.Producto',
        on_delete=models.PROTECT,
        related_name='ventas'
    )
    cantidad = models.DecimalField(max_digits=10, decimal_places=2)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        db_table = 'detalle_venta'
        verbose_name = 'Detalle de Venta'
        verbose_name_plural = 'Detalles de Venta'
    
    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)


class Pago(models.Model):
    """Modelo para pagos de ventas"""
    
    METODO_CHOICES = [
        ('efectivo', 'Efectivo'),
        ('transferencia', 'Transferencia'),
        ('qr', 'QR'),
        ('tarjeta', 'Tarjeta'),
    ]
    
    venta = models.ForeignKey(
        Venta,
        on_delete=models.CASCADE,
        related_name='pagos'
    )
    metodo = models.CharField(max_length=20, choices=METODO_CHOICES)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    referencia = models.CharField(max_length=100, blank=True)
    fecha_pago = models.DateTimeField(default=timezone.now)
    
    class Meta:
        db_table = 'pagos'
        verbose_name = 'Pago'
        verbose_name_plural = 'Pagos'
    
    def __str__(self):
        return f"Pago {self.get_metodo_display()} - {self.monto}"
