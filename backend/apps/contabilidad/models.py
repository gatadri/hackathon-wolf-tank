from django.db import models
from django.utils import timezone


class MovimientoFinanciero(models.Model):
    """Modelo para movimientos financieros (ingresos y egresos)"""
    
    TIPO_CHOICES = [
        ('ingreso', 'Ingreso'),
        ('egreso', 'Egreso'),
    ]
    
    CATEGORIA_INGRESO_CHOICES = [
        ('venta', 'Venta'),
        ('otro_ingreso', 'Otro Ingreso'),
    ]
    
    CATEGORIA_EGRESO_CHOICES = [
        ('compra', 'Compra'),
        ('salario', 'Salario'),
        ('alquiler', 'Alquiler'),
        ('servicios', 'Servicios'),
        ('transporte', 'Transporte'),
        ('otro_egreso', 'Otro Egreso'),
    ]
    
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, verbose_name='Tipo')
    categoria = models.CharField(max_length=50, verbose_name='Categoría')
    monto = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Monto')
    descripcion = models.TextField(verbose_name='Descripción')
    fecha = models.DateField(default=timezone.now, verbose_name='Fecha')
    
    referencia = models.CharField(
        max_length=100,
        blank=True,
        verbose_name='Referencia (ID venta, compra, etc.)'
    )
    
    usuario = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='movimientos_financieros'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'movimientos_financieros'
        verbose_name = 'Movimiento Financiero'
        verbose_name_plural = 'Movimientos Financieros'
        ordering = ['-fecha']
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.monto} - {self.fecha}"
