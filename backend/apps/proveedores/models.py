from django.db import models
from django.utils import timezone


class Proveedor(models.Model):
    """Modelo para proveedores"""
    
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    telefono = models.CharField(max_length=20, verbose_name='Teléfono')
    email = models.EmailField(blank=True, verbose_name='Email')
    direccion = models.TextField(blank=True, verbose_name='Dirección')
    contacto = models.CharField(max_length=200, blank=True, verbose_name='Persona de contacto')
    notas = models.TextField(blank=True, verbose_name='Notas')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'proveedores'
        verbose_name = 'Proveedor'
        verbose_name_plural = 'Proveedores'
    
    def __str__(self):
        return self.nombre


class Compra(models.Model):
    """Modelo para compras a proveedores"""
    
    proveedor = models.ForeignKey(
        Proveedor,
        on_delete=models.PROTECT,
        related_name='compras'
    )
    fecha = models.DateField(default=timezone.now, verbose_name='Fecha')
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Total')
    notas = models.TextField(blank=True, verbose_name='Notas')
    
    usuario = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='compras_registradas'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'compras'
        verbose_name = 'Compra'
        verbose_name_plural = 'Compras'
        ordering = ['-fecha']
    
    def __str__(self):
        return f"Compra #{self.id} - {self.proveedor.nombre}"


class DetalleCompra(models.Model):
    """Modelo para detalles de compra"""
    
    compra = models.ForeignKey(
        Compra,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    producto = models.ForeignKey(
        'inventario.Producto',
        on_delete=models.PROTECT,
        related_name='compras'
    )
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Cantidad')
    costo = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Costo unitario')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Subtotal')
    
    class Meta:
        db_table = 'detalle_compra'
        verbose_name = 'Detalle de Compra'
        verbose_name_plural = 'Detalles de Compra'
    
    def __str__(self):
        return f"{self.producto.nombre} x {self.cantidad}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.costo
        super().save(*args, **kwargs)
        
        # Actualizar inventario
        stock_anterior = self.producto.stock_actual
        self.producto.stock_actual += self.cantidad
        self.producto.precio_compra = self.costo  # Actualizar precio de compra
        self.producto.save()
        
        # Registrar movimiento
        from apps.inventario.models import MovimientoInventario
        MovimientoInventario.objects.create(
            producto=self.producto,
            tipo='entrada',
            cantidad=self.cantidad,
            stock_anterior=stock_anterior,
            stock_nuevo=self.producto.stock_actual,
            motivo=f'Compra #{self.compra.id}',
            referencia=str(self.compra.id),
            usuario=self.compra.usuario
        )
