from django.db import models
from django.utils import timezone
import secrets
import string


class Cupon(models.Model):
    """Modelo para cupones de fidelización"""
    
    codigo = models.CharField(max_length=20, unique=True, verbose_name='Código')
    cliente = models.ForeignKey(
        'clientes.Cliente',
        on_delete=models.CASCADE,
        related_name='cupones'
    )
    descuento = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='Descuento (monto fijo)'
    )
    fecha_expiracion = models.DateField(verbose_name='Fecha de expiración')
    usado = models.BooleanField(default=False, verbose_name='Usado')
    fecha_uso = models.DateTimeField(null=True, blank=True, verbose_name='Fecha de uso')
    
    venta_origen = models.ForeignKey(
        'ventas.Venta',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cupones_generados',
        verbose_name='Venta que generó el cupón'
    )
    venta_uso = models.ForeignKey(
        'ventas.Venta',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cupones_usados',
        verbose_name='Venta donde se usó el cupón'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'cupones'
        verbose_name = 'Cupón'
        verbose_name_plural = 'Cupones'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.codigo} - {self.cliente.nombre}"
    
    @staticmethod
    def generar_codigo():
        """Genera un código único para el cupón"""
        while True:
            codigo = ''.join(secrets.choice(string.ascii_uppercase + string.digits) for _ in range(8))
            if not Cupon.objects.filter(codigo=codigo).exists():
                return codigo
    
    @classmethod
    def generar_cupon_fidelidad(cls, cliente, venta, dias_expiracion=90):
        """Genera un cupón de fidelidad automático"""
        from datetime import timedelta
        
        # Calcular descuento (5% del total de la venta, mínimo 5, máximo 50)
        descuento = min(max(venta.total * 0.05, 5), 50)
        
        cupon = cls.objects.create(
            codigo=cls.generar_codigo(),
            cliente=cliente,
            descuento=descuento,
            fecha_expiracion=timezone.now().date() + timedelta(days=dias_expiracion),
            venta_origen=venta
        )
        
        return cupon
    
    def es_valido(self):
        """Verifica si el cupón es válido"""
        if self.usado:
            return False, "El cupón ya fue usado"
        
        if timezone.now().date() > self.fecha_expiracion:
            return False, "El cupón ha expirado"
        
        return True, "Cupón válido"
    
    def usar(self, venta):
        """Marca el cupón como usado"""
        self.usado = True
        self.fecha_uso = timezone.now()
        self.venta_uso = venta
        self.save()
