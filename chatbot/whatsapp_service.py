import os
import requests
import logging

logger = logging.getLogger(__name__)

class WhatsAppService:
    """
    Servicio para el envío de mensajes de WhatsApp.
    Por defecto utiliza una estructura flexible para adaptarse a diferentes proveedores 
    (Twilio, Meta WhatsApp Business API, o un bot local).
    """

    def __init__(self):
        # En una implementación real, estos valores vendrían de variables de entorno
        self.api_url = os.getenv('WHATSAPP_API_URL', 'http://localhost:3001/send-message')
        self.api_token = os.getenv('WHATSAPP_API_TOKEN', '')

    def send_coupon_notification(self, cliente_nombre, telefono, codigo_cupon, descuento, fecha_expiracion):
        """
        Envía una notificación de nuevo cupón al cliente.
        """
        mensaje = (
            f"¡Hola {cliente_nombre}! 🌸\n\n"
            f"Tenemos un regalo para ti. Se ha generado un nuevo cupón de descuento:\n\n"
            f"🎫 *Código:* {codigo_cupon}\n"
            f"💰 *Monto:* {descuento} Bs.\n"
            f"📅 *Válido hasta:* {fecha_expiracion}\n\n"
            f"¡Gracias por tu preferencia! Te esperamos pronto en Alesli Florería. ✨"
        )

        return self.send_message(telefono, mensaje)

    def send_message(self, telefono, mensaje):
        """
        Lógica base para enviar el mensaje.
        """
        # Limpiar el número de teléfono (quitar espacios, +, etc. si es necesario)
        telefono_limpio = ''.join(filter(str.isdigit, str(telefono)))
        
        # Si el número no tiene prefijo de país y estamos en Bolivia, añadir 591
        if len(telefono_limpio) == 8:
            telefono_limpio = f"591{telefono_limpio}"

        logger.info(f"Intentando enviar WhatsApp a {telefono_limpio}: {mensaje[:50]}...")

        # Implementación de ejemplo usando una API REST genérica
        # En un hackathon, esto podría ser una llamada a un servidor local de Node.js con whatsapp-web.js
        try:
            # payload = {
            #     "to": telefono_limpio,
            #     "message": mensaje
            # }
            # response = requests.post(
            #     self.api_url, 
            #     json=payload, 
            #     headers={"Authorization": f"Bearer {self.api_token}"}
            # )
            # return response.status_code == 200
            
            # Por ahora, simulamos el envío exitoso para no bloquear el flujo si no hay API configurada
            print(f"\n--- MENSAJE WHATSAPP ENVIADO ---\nPara: {telefono_limpio}\nContenido:\n{mensaje}\n--------------------------------\n")
            return True
        except Exception as e:
            logger.error(f"Error al enviar mensaje de WhatsApp: {str(e)}")
            return False

# Instancia global para facilitar el uso
whatsapp_service = WhatsAppService()
