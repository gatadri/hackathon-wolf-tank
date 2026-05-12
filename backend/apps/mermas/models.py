from django.db import models
from django.utils import timezone


class Merma(models.Model):
    """Modelo para control de mermas"""
    
    MOTIVO_CHOICES = [
        ('marchito', 'Marchito'),
        ('roto', 'Roto'),
        ('sobrante', 'Sobrante'),
        ('vencido', 'Vencido'),
        ('otro', 'Otro'),
    ]
    
    producto = models.ForeignKey(
        'inventario.Producto',
        on_delete=models.PROTECT,
        related_name='mermas'
    )
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Cantidad')
    motivo = models.CharField(max_length=20, choices=MOTIVO_CHOICES, verbose_name='Motivo')
    descripcion = models.TextField(blank=True, verbose_name='Descripción adicional')
    costo_estimado = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='Costo estimado'
    )
    
    usuario = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='mermas_registradas'
    )
    
    fecha = models.DateField(default=timezone.now, verbose_name='Fecha')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'mermas'
        verbose_name = 'Merma'
        verbose_name_plural = 'Mermas'
        ordering = ['-fecha']
    
    def __str__(self):
        return f"Merma: {self.producto.nombre} - {self.cantidad}"
    
    def save(self, *args, **kwargs):
        # Calcular costo estimado si no se proporciona
        if not self.costo_estimado:
            self.costo_estimado = self.producto.precio_compra * self.cantidad
        
        super().save(*args, **kwargs)
        
        # Descontar del inventario
        self.producto.stock_actual -= self.cantidad
        self.producto.save()
        
        # Registrar movimiento de inventario
        from apps.inventario.models import MovimientoInventario
        MovimientoInventario.objects.create(
            producto=self.producto,
            tipo='merma',
            cantidad=self.cantidad,
            stock_anterior=self.producto.stock_actual + self.cantidad,
            stock_nuevo=self.producto.stock_actual,
            motivo=f"Merma: {self.get_motivo_display()}",
            referencia=str(self.id),
            usuario=self.usuario
        )
