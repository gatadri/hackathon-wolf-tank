from django.db import models
from django.utils import timezone


class Pedido(models.Model):
    """Modelo para pedidos programados"""
    
    ESTADO_CHOICES = [
        ('pendiente', 'Pendiente'),
        ('preparacion', 'En Preparación'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    cliente = models.ForeignKey(
        'clientes.Cliente',
        on_delete=models.PROTECT,
        related_name='pedidos'
    )
    fecha_entrega = models.DateField(verbose_name='Fecha de entrega')
    hora_entrega = models.TimeField(verbose_name='Hora de entrega')
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='pendiente')
    
    descripcion = models.TextField(verbose_name='Descripción del pedido')
    direccion_entrega = models.TextField(verbose_name='Dirección de entrega')
    notas = models.TextField(blank=True, verbose_name='Notas adicionales')
    
    adelanto = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='Adelanto')
    total = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Total')
    
    usuario_registro = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='pedidos_registrados'
    )
    
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'pedidos'
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['fecha_entrega', 'hora_entrega']
    
    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.nombre} - {self.fecha_entrega}"
    
    @property
    def saldo_pendiente(self):
        """Calcula el saldo pendiente del pedido"""
        return self.total - self.adelanto
    
    @property
    def es_proximo(self):
        """Determina si el pedido es próximo (dentro de 3 días)"""
        from datetime import date, timedelta
        hoy = date.today()
        return hoy <= self.fecha_entrega <= hoy + timedelta(days=3)


class FechaEspecial(models.Model):
    """Modelo para fechas especiales globales"""
    
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    fecha = models.DateField(verbose_name='Fecha')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    color = models.CharField(max_length=7, default='#FF0000', verbose_name='Color (hex)')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    
    class Meta:
        db_table = 'fechas_especiales'
        verbose_name = 'Fecha Especial'
        verbose_name_plural = 'Fechas Especiales'
        ordering = ['fecha']
    
    def __str__(self):
        return f"{self.nombre} - {self.fecha}"
    
    @property
    def dias_hasta_fecha(self):
        """Calcula los días hasta la fecha"""
        from datetime import date
        hoy = date.today()
        return (self.fecha - hoy).days
    
    @property
    def es_proxima(self):
        """Determina si la fecha está próxima (dentro de 30 días)"""
        return 0 <= self.dias_hasta_fecha <= 30
