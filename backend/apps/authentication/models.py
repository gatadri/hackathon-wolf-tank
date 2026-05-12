from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class Rol(models.Model):
    """Modelo para roles de usuario"""
    ADMINISTRADOR = 'administrador'
    VENDEDOR = 'vendedor'
    CAJERO = 'cajero'
    
    ROLES_CHOICES = [
        (ADMINISTRADOR, 'Administrador'),
        (VENDEDOR, 'Vendedor'),
        (CAJERO, 'Cajero'),
    ]
    
    nombre = models.CharField(max_length=50, choices=ROLES_CHOICES, unique=True)
    descripcion = models.TextField(blank=True)
    
    class Meta:
        db_table = 'roles'
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'
    
    def __str__(self):
        return self.get_nombre_display()


class UsuarioManager(BaseUserManager):
    """Manager personalizado para el modelo Usuario"""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')
        
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('activo', True)
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser debe tener is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser debe tener is_superuser=True.')
        
        return self.create_user(email, password, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """Modelo personalizado de Usuario"""
    
    email = models.EmailField(unique=True, verbose_name='Email')
    nombre = models.CharField(max_length=150, verbose_name='Nombre completo')
    rol = models.ForeignKey(Rol, on_delete=models.PROTECT, related_name='usuarios', null=True, blank=True)
    activo = models.BooleanField(default=True, verbose_name='Activo')
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=timezone.now, verbose_name='Fecha de creación')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Última actualización')
    
    objects = UsuarioManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nombre']
    
    class Meta:
        db_table = 'usuarios'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.nombre} ({self.email})"
    
    def tiene_permiso(self, permiso):
        """Verifica si el usuario tiene un permiso específico basado en su rol"""
        if not self.rol:
            return False
        
        permisos_por_rol = {
            'administrador': ['*'],  # Acceso total
            'vendedor': ['ventas', 'clientes', 'pedidos', 'inventario_lectura'],
            'cajero': ['ventas', 'pagos'],
        }
        
        permisos = permisos_por_rol.get(self.rol.nombre, [])
        return '*' in permisos or permiso in permisos


class TokenRecuperacion(models.Model):
    """Modelo para tokens de recuperación de contraseña"""
    
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='tokens_recuperacion')
    token = models.CharField(max_length=100, unique=True)
    usado = models.BooleanField(default=False)
    fecha_expiracion = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'tokens_recuperacion'
        verbose_name = 'Token de Recuperación'
        verbose_name_plural = 'Tokens de Recuperación'
    
    def __str__(self):
        return f"Token para {self.usuario.email}"
    
    def es_valido(self):
        """Verifica si el token es válido"""
        return not self.usado and timezone.now() < self.fecha_expiracion
