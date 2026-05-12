from django.db import models
from django.utils import timezone


class Cliente(models.Model):
    """Modelo para clientes"""
    
    nombre = models.CharField(max_length=200, verbose_name='Nombre completo')
    telefono = models.CharField(max_length=20, verbose_name='Teléfono')
    email = models.EmailField(blank=True, null=True, verbose_name='Email')
    direccion = models.TextField(blank=True, verbose_name='Dirección')
    notas = models.TextField(blank=True, verbose_name='Notas')
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Fecha de registro')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    
    class Meta:
        db_table = 'clientes'
        verbose_name = 'Cliente'
        verbose_name_plural = 'Clientes'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.nombre} - {self.telefono}"
    
    @property
    def total_compras(self):
        """Calcula el total de compras del cliente"""
        from apps.ventas.models import Venta
        return Venta.objects.filter(cliente=self, estado='completado').count()
    
    @property
    def total_gastado(self):
        """Calcula el total gastado por el cliente"""
        from apps.ventas.models import Venta
        from django.db.models import Sum
        total = Venta.objects.filter(
            cliente=self, 
            estado='completado'
        ).aggregate(total=Sum('total'))['total']
        return total or 0
    
    @property
    def es_frecuente(self):
        """Determina si es un cliente frecuente (más de 5 compras)"""
        return self.total_compras >= 5
    
    @property
    def es_vip(self):
        """Determina si es un cliente VIP (más de 10 compras o más de 1000 en total)"""
        return self.total_compras >= 10 or self.total_gastado >= 1000


class ClienteFechaImportante(models.Model):
    """Modelo para fechas importantes de clientes"""
    
    TIPO_FECHA_CHOICES = [
        ('cumpleanos', 'Cumpleaños'),
        ('aniversario', 'Aniversario'),
        ('otro', 'Otro'),
    ]
    
    cliente = models.ForeignKey(
        Cliente, 
        on_delete=models.CASCADE, 
        related_name='fechas_importantes'
    )
    tipo_fecha = models.CharField(
        max_length=20, 
        choices=TIPO_FECHA_CHOICES,
        verbose_name='Tipo de fecha'
    )
    fecha = models.DateField(verbose_name='Fecha')
    descripcion = models.CharField(max_length=200, blank=True, verbose_name='Descripción')
    recordatorio_activo = models.BooleanField(default=True, verbose_name='Recordatorio activo')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'clientes_fechas_importantes'
        verbose_name = 'Fecha Importante'
        verbose_name_plural = 'Fechas Importantes'
        ordering = ['fecha']
    
    def __str__(self):
        return f"{self.cliente.nombre} - {self.get_tipo_fecha_display()} - {self.fecha}"
    
    @property
    def dias_hasta_fecha(self):
        """Calcula los días hasta la próxima ocurrencia de la fecha"""
        from datetime import date
        hoy = date.today()
        proxima_fecha = self.fecha.replace(year=hoy.year)
        
        if proxima_fecha < hoy:
            proxima_fecha = proxima_fecha.replace(year=hoy.year + 1)
        
        return (proxima_fecha - hoy).days
    
    @property
    def es_proximo(self):
        """Determina si la fecha está próxima (dentro de 30 días)"""
        return 0 <= self.dias_hasta_fecha <= 30
