"""
Uygulama başlatıcı.
Tüm agent'ları ve Telegram bot'u başlatır.
"""

import logging
import asyncio

from config import settings
from agents import (
    InputAgent, ImageAgent, ContentAgent,
    AssemblyAgent, DomainAgent, DeployAgent, Orchestrator
)
from utils import SupabaseClient, NotificationService
from telegram_bot import FriseurBot


logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


def create_orchestrator(bot_instance) -> Orchestrator:
    db = SupabaseClient(settings.supabase_url, settings.supabase_service_role_key)
    notifier = NotificationService(
        bot=bot_instance,
        resend_api_key=settings.resend_api_key,
        from_email=settings.resend_from_email,
        admin_chat_id=settings.telegram_admin_chat_id
    )

    return Orchestrator(
        input_agent=InputAgent(settings.openai_api_key),
        image_agent=ImageAgent(settings.openai_api_key, str(settings.builds_dir)),
        content_agent=ContentAgent(settings.openai_api_key),
        assembly_agent=AssemblyAgent(
            github_token=settings.github_token,
            github_org=settings.github_org,
            templates_dir=str(settings.templates_dir),
            builds_dir=str(settings.builds_dir),
            openai_api_key=settings.openai_api_key,
        ),
        domain_agent=DomainAgent(
            api_user=settings.namecheap_api_user,
            api_key=settings.namecheap_api_key,
            client_ip=settings.namecheap_client_ip,
            api_url=settings.namecheap_api_url,
            base_domain=settings.base_domain,
        ),
        deploy_agent=DeployAgent(
            vercel_token=settings.vercel_token,
            vercel_team_id=settings.vercel_team_id,
            # Rezervasyon/sipariş sitelerinin API route'ları için sunucu tarafı anahtarlar
            extra_env={
                "SUPABASE_SECRET_KEY": settings.supabase_service_role_key,
                "RESEND_API_KEY": settings.resend_api_key,
                "RESEND_FROM_EMAIL": settings.resend_from_email,
                "TWILIO_ACCOUNT_SID": settings.twilio_account_sid,
                "TWILIO_AUTH_TOKEN": settings.twilio_auth_token,
                "TWILIO_FROM_NUMBER": settings.twilio_from_number,
            },
        ),
        db=db,
        notifier=notifier,
        supabase_url=settings.supabase_url,
        # Web sitelerine yalnızca publishable (public) key gömülür —
        # secret key ASLA siteye gitmez (bkz. GUVENLIK.md)
        supabase_anon_key=settings.supabase_publishable_key,
    )


def main():
    # Bot'u placeholder ile oluştur, orchestrator sonra eklenir
    bot_app_holder = {}

    class BotProxy:
        async def send_message(self, chat_id, text, **kwargs):
            if "app" in bot_app_holder:
                await bot_app_holder["app"].bot.send_message(chat_id=chat_id, text=text, **kwargs)

    orchestrator = create_orchestrator(BotProxy())
    friseur_bot = FriseurBot(
        settings.telegram_bot_token, orchestrator,
        admin_chat_id=settings.telegram_admin_chat_id,
    )
    app = friseur_bot.build_app()
    bot_app_holder["app"] = app

    logger.info("FriseurDeutschland başlatılıyor...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
