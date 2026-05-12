from django.db import models
from django.utils import timezone
from django.core.exceptions import ValidationError


class Categoria(models.Model):
    """Modelo para categorías de productos"""
    
    TIPO_CHOICES = [
        ('materia_prima', 'Materia Prima'),
        ('producto_terminado', 'Producto Terminado'),
    ]
    
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, verbose_name='Tipo')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    
    class Meta:
        db_table = 'categorias'
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
    
    def __str__(self):
        return f"{self.nombre} ({self.get_tipo_display()})"


class Producto(models.Model):
    """Modelo para productos e inventario"""
    
    UNIDAD_CHOICES = [
        ('unidad', 'Unidad'),
        ('docena', 'Docena'),
        ('metro', 'Metro'),
        ('kilogramo', 'Kilogramo'),
        ('litro', 'Litro'),
        ('paquete', 'Paquete'),
    ]
    
    codigo = models.CharField(max_length=50, unique=True, verbose_name='Código')
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    categoria = models.ForeignKey(
        Categoria, 
        on_delete=models.PROTECT, 
        related_name='productos'
    )
    
    # Inventario
    stock_actual = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        verbose_name='Stock actual'
    )
    stock_minimo = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        default=0,
        verbose_name='Stock mínimo'
    )
    unidad = models.CharField(
        max_length=20, 
        choices=UNIDAD_CHOICES,
        verbose_name='Unidad de medida'
    )
    
    # Características
    perecible = models.BooleanField(default=False, verbose_name='Es perecible')
    dias_vida_util = models.IntegerField(
        null=True, 
        blank=True,
        verbose_name='Días de vida útil'
    )
    
    # Precios
    precio_compra = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=0,
        verbose_name='Precio de compra'
    )
    precio_venta = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        default=0,
        verbose_name='Precio de venta'
    )
    
    # Receta (para productos terminados)
    tiene_receta = models.BooleanField(default=False, verbose_name='Tiene receta/BOM')
    
    # Metadata
    activo = models.BooleanField(default=True, verbose_name='Activo')
    imagen = models.ImageField(upload_to='productos/', null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'productos'
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre}"
    
    @property
    def stock_bajo(self):
        """Verifica si el stock está bajo"""
        return self.stock_actual <= self.stock_minimo
    
    @property
    def valor_inventario(self):
        """Calcula el valor del inventario actual"""
        return self.stock_actual * self.precio_compra
    
    def clean(self):
        if self.stock_actual < 0:
            raise ValidationError('El stock no puede ser negativo')


class MovimientoInventario(models.Model):
    """Modelo para movimientos de inventario"""
    
    TIPO_CHOICES = [
        ('entrada', 'Entrada'),
        ('salida', 'Salida'),
        ('ajuste', 'Ajuste'),
        ('merma', 'Merma'),
    ]
    
    producto = models.ForeignKey(
        Producto, 
        on_delete=models.PROTECT, 
        related_name='movimientos'
    )
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES, verbose_name='Tipo')
    cantidad = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Cantidad')
    stock_anterior = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Stock anterior')
    stock_nuevo = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='Stock nuevo')
    
    motivo = models.CharField(max_length=200, verbose_name='Motivo')
    referencia = models.CharField(
        max_length=100, 
        blank=True,
        verbose_name='Referencia (ID venta, compra, etc.)'
    )
    
    usuario = models.ForeignKey(
        'authentication.Usuario',
        on_delete=models.PROTECT,
        related_name='movimientos_inventario'
    )
    
    fecha_movimiento = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'movimientos_inventario'
        verbose_name = 'Movimiento de Inventario'
        verbose_name_plural = 'Movimientos de Inventario'
        ordering = ['-fecha_movimiento']
    
    def __str__(self):
        return f"{self.get_tipo_display()} - {self.producto.nombre} - {self.cantidad}"


class Receta(models.Model):
    """Modelo para recetas/BOM de productos terminados"""
    
    producto = models.OneToOneField(
        Producto,
        on_delete=models.CASCADE,
        related_name='receta',
        limit_choices_to={'categoria__tipo': 'producto_terminado'}
    )
    nombre = models.CharField(max_length=200, verbose_name='Nombre de la receta')
    descripcion = models.TextField(blank=True, verbose_name='Descripción')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'recetas'
        verbose_name = 'Receta'
        verbose_name_plural = 'Recetas'
    
    def __str__(self):
        return f"Receta: {self.producto.nombre}"
    
    @property
    def costo_total(self):
        """Calcula el costo total de la receta"""
        total = sum(
            detalle.producto_material.precio_compra * detalle.cantidad
            for detalle in self.detalles.all()
        )
        return total
    
    def verificar_disponibilidad(self, cantidad_producir=1):
        """Verifica si hay suficientes materiales para producir"""
        faltantes = []
        for detalle in self.detalles.all():
            cantidad_necesaria = detalle.cantidad * cantidad_producir
            if detalle.producto_material.stock_actual < cantidad_necesaria:
                faltantes.append({
                    'material': detalle.producto_material.nombre,
                    'necesario': cantidad_necesaria,
                    'disponible': detalle.producto_material.stock_actual,
                    'faltante': cantidad_necesaria - detalle.producto_material.stock_actual
                })
        return faltantes


class RecetaDetalle(models.Model):
    """Modelo para detalles de recetas (materiales necesarios)"""
    
    receta = models.ForeignKey(
        Receta,
        on_delete=models.CASCADE,
        related_name='detalles'
    )
    producto_material = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name='usado_en_recetas',
        limit_choices_to={'categoria__tipo': 'materia_prima'}
    )
    cantidad = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='Cantidad necesaria'
    )
    
    class Meta:
        db_table = 'recetas_detalle'
        verbose_name = 'Detalle de Receta'
        verbose_name_plural = 'Detalles de Recetas'
        unique_together = ['receta', 'producto_material']
    
    def __str__(self):
        return f"{self.receta.producto.nombre} - {self.producto_material.nombre} ({self.cantidad})"
    
    @property
    def costo_linea(self):
        """Calcula el costo de esta línea de la receta"""
        return self.producto_material.precio_compra * self.cantidad
