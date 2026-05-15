from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Cupon
from chatbot.whatsapp_service import whatsapp_service
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Cupon)
def enviar_whatsapp_nuevo_cupon(sender, instance, created, **kwargs):
    """
    Se activa cuando se crea un nuevo cupón.
    Envía una notificación por WhatsApp al cliente asociado.
    """
    if created:
        try:
            cliente = instance.cliente
            # Solo enviar si el cliente tiene teléfono registrado
            if cliente.telefono:
                whatsapp_service.send_coupon_notification(
                    cliente_nombre=cliente.nombre,
                    telefono=cliente.telefono,
                    codigo_cupon=instance.codigo,
                    descuento=instance.descuento,
                    fecha_expiracion=instance.fecha_expiracion.strftime('%d/%m/%Y')
                )
                logger.info(f"Notificación de cupón enviada a {cliente.nombre} ({cliente.telefono})")
            else:
                logger.warning(f"El cliente {cliente.nombre} no tiene un teléfono registrado para el cupón {instance.codigo}")
        except Exception as e:
            logger.error(f"Error al procesar la señal de WhatsApp para el cupón {instance.codigo}: {str(e)}")
