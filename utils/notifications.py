"""E-posta (Resend) ve Telegram bildirimleri."""

import logging
from models.state import RestaurantProject

logger = logging.getLogger(__name__)


class NotificationService:
    def __init__(self, bot, resend_api_key: str, from_email: str, admin_chat_id: str):
        self.bot = bot
        self.resend_api_key = resend_api_key
        self.from_email = from_email
        self.admin_chat_id = admin_chat_id

    async def notify_telegram(self, chat_id: str, message: str) -> None:
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode="Markdown"
            )
        except Exception:
            # Mesaj içeriği (örn. hata metinlerindeki _ ve * karakterleri)
            # Markdown'ı bozabiliyor — düz metin olarak tekrar dene.
            try:
                await self.bot.send_message(chat_id=chat_id, text=message)
            except Exception as e:
                logger.error(f"Telegram bildirimi gönderilemedi: {e}")

    async def notify_telegram_with_keyboard(self, chat_id: str, message: str, reply_markup) -> None:
        try:
            await self.bot.send_message(
                chat_id=chat_id,
                text=message,
                parse_mode="Markdown",
                reply_markup=reply_markup
            )
        except Exception:
            try:
                await self.bot.send_message(chat_id=chat_id, text=message, reply_markup=reply_markup)
            except Exception as e:
                logger.error(f"Telegram bildirimi gönderilemedi: {e}")

    async def notify_admin(self, message: str) -> None:
        await self.notify_telegram(self.admin_chat_id, f"⚠️ ADMIN: {message}")

    async def send_completion_email(self, project: RestaurantProject) -> None:
        if not project.content.email:
            return
        try:
            import resend
            resend.api_key = self.resend_api_key
            resend.Emails.send({
                "from": self.from_email,
                "to": project.content.email,
                "subject": f"Ihre Website ist live: {project.live_url}",
                "html": f"""
<h2>Ihre Restaurant-Website ist jetzt online!</h2>
<p>Sehr geehrte Damen und Herren,</p>
<p>Ihre Website <strong>{project.restaurant_name}</strong> ist jetzt erreichbar unter:</p>
<p><a href="{project.live_url}">{project.live_url}</a></p>
<h3>Admin-Bereich</h3>
<p>Verwalten Sie Reservierungen, Bestellungen und Ihre PayPal-Einstellungen unter:<br>
<a href="{project.live_url}/admin">{project.live_url}/admin</a></p>
<p>Mit freundlichen Grüßen</p>
                """
            })
        except Exception as e:
            logger.error(f"E-posta gönderilemedi: {e}")
