from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import Usuario, Rol, TokenRecuperacion
from datetime import timedelta
from django.utils import timezone
import secrets


class RolSerializer(serializers.ModelSerializer):
    class Meta:
        model = Rol
        fields = ['id', 'nombre', 'descripcion']


class UsuarioSerializer(serializers.ModelSerializer):
    rol_nombre = serializers.CharField(source='rol.get_nombre_display', read_only=True)
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = Usuario
        fields = ['id', 'email', 'nombre', 'rol', 'rol_nombre', 'activo', 'created_at', 'password']
        read_only_fields = ['id', 'created_at']
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        usuario = Usuario(**validated_data)
        if password:
            usuario.set_password(password)
        usuario.save()
        return usuario
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        if email and password:
            usuario = authenticate(request=self.context.get('request'),
                                 username=email, password=password)
            
            if not usuario:
                raise serializers.ValidationError('Credenciales inválidas')
            
            if not usuario.activo:
                raise serializers.ValidationError('Usuario inactivo')
            
            data['usuario'] = usuario
            return data
        else:
            raise serializers.ValidationError('Email y contraseña son requeridos')


class CambiarPasswordSerializer(serializers.Serializer):
    password_actual = serializers.CharField(write_only=True)
    password_nuevo = serializers.CharField(write_only=True)
    password_confirmacion = serializers.CharField(write_only=True)
    
    def validate(self, data):
        if data['password_nuevo'] != data['password_confirmacion']:
            raise serializers.ValidationError('Las contraseñas no coinciden')
        
        if len(data['password_nuevo']) < 8:
            raise serializers.ValidationError('La contraseña debe tener al menos 8 caracteres')
        
        return data


class RecuperarPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    
    def validate_email(self, value):
        try:
            usuario = Usuario.objects.get(email=value, activo=True)
        except Usuario.DoesNotExist:
            raise serializers.ValidationError('No existe un usuario con este email')
        return value
    
    def save(self):
        email = self.validated_data['email']
        usuario = Usuario.objects.get(email=email)
        
        # Generar token único
        token = secrets.token_urlsafe(32)
        fecha_expiracion = timezone.now() + timedelta(hours=24)
        
        # Crear token de recuperación
        token_recuperacion = TokenRecuperacion.objects.create(
            usuario=usuario,
            token=token,
            fecha_expiracion=fecha_expiracion
        )
        
        return token_recuperacion


class ResetPasswordSerializer(serializers.Serializer):
    token = serializers.CharField()
    password_nuevo = serializers.CharField(write_only=True)
    password_confirmacion = serializers.CharField(write_only=True)
    
    def validate(self, data):
        if data['password_nuevo'] != data['password_confirmacion']:
            raise serializers.ValidationError('Las contraseñas no coinciden')
        
        if len(data['password_nuevo']) < 8:
            raise serializers.ValidationError('La contraseña debe tener al menos 8 caracteres')
        
        try:
            token_obj = TokenRecuperacion.objects.get(token=data['token'])
            if not token_obj.es_valido():
                raise serializers.ValidationError('Token inválido o expirado')
            data['token_obj'] = token_obj
        except TokenRecuperacion.DoesNotExist:
            raise serializers.ValidationError('Token inválido')
        
        return data
    
    def save(self):
        token_obj = self.validated_data['token_obj']
        password_nuevo = self.validated_data['password_nuevo']
        
        usuario = token_obj.usuario
        usuario.set_password(password_nuevo)
        usuario.save()
        
        token_obj.usado = True
        token_obj.save()
        
        return usuario
