"""
Telegram Bot — Giriş noktası
Kullanıcıdan fotoğraf + sesli mesaj alır, pipeline'ı başlatır.
"""

import logging
import os
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove,
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    CallbackQueryHandler, ConversationHandler, filters, ContextTypes
)

from models.state import SalonProject
from models.template_catalog import TEMPLATE_CATALOG, TEMPLATE_ORDER
from utils.auth import hash_password, verify_password, phones_match

logger = logging.getLogger(__name__)

MAX_AUTH_ATTEMPTS = 3

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE_RE = re.compile(r"\+?\d[\d ()/\-]{6,}\d")


def parse_contact_text(text: str) -> dict:
    """Tek mesajdan isim, telefon ve e-posta ayrıştırır (AI tokeni harcamadan)."""
    email_match = EMAIL_RE.search(text)
    email = email_match.group(0) if email_match else ""
    rest = text.replace(email, " ") if email else text

    phone_match = PHONE_RE.search(rest)
    phone = phone_match.group(0).strip() if phone_match else ""
    if phone_match:
        rest = rest.replace(phone_match.group(0), " ")

    name = re.sub(r"[,;|]+", " ", rest)
    name = " ".join(name.split()).strip()
    return {"name": name, "phone": phone, "email": email}

# Conversation states — site oluşturma akışı
AUTH_USERNAME, AUTH_PASSWORD, COLLECTING, ASKING_DOMAIN_PREF, ASKING_PHONE_VERIFY, ASKING_LOGO = range(6)

# Conversation states — değişiklik akışı (/degisiklik)
CHANGE_SELECT_PROJECT, CHANGE_DESCRIBE = range(10, 12)

DOMAIN_PREF_TEXT = """
🌐 Son bir soru: Web siteniz için domain tercihiniz nedir?

🆓 *Ücretsiz subdomain* — örn: `haarstudio-berlin.friseurdeutschland.de`
   Hemen yayına alınır, ek ücret yok.

💳 *Kendi domain adresiniz* — örn: `haarstudio-berlin.de`
   Yıllık domain ücreti gerektirir, daha profesyonel görünür.
"""

WELCOME_TEXT = """
👋 Merhaba! Ben FriseurDeutschland web sitesi asistanıyım.

Kuaför salonunuz için otomatik olarak profesyonel bir randevu web sitesi oluşturacağım.

Lütfen şunları gönderin:
📸 **Fotoğraflar** — Salon içi, dışı, çalışan görselleri
🎤 **Sesli mesaj veya yazı** — Salon adı, adres, telefon, açılış saatleri, özellikler

Türkçe, Almanca veya İngilizce yazabilirsiniz.

Ne zaman hazır olursanız /gonder komutunu kullanın.
İptal etmek için: /iptal
"""

COLLECTING_TEXT = "✅ Aldım! Devam edin veya /gonder yazarak işlemi başlatın."


class FriseurBot:
    def __init__(self, token: str, orchestrator, downloads_dir: str = "./downloads", admin_chat_id: str = ""):
        self.token = token
        self.orchestrator = orchestrator
        self.admin_chat_id = str(admin_chat_id)
        self.downloads_dir = Path(downloads_dir)
        self.downloads_dir.mkdir(exist_ok=True)

    def _init_collection(self, context: ContextTypes.DEFAULT_TYPE) -> None:
        context.user_data["photos"] = []
        context.user_data["voice_path"] = None
        context.user_data["description"] = ""

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        context.user_data.clear()
        user_id = str(update.effective_user.id)

        # Telegram hesabı zaten bir kullanıcıya bağlıysa giriş istenmez
        try:
            bot_user = await self.orchestrator.db.get_bot_user_by_telegram(user_id)
        except Exception as e:
            logger.error(f"bot_users sorgusu başarısız: {e}")
            await update.message.reply_text(
                "⚠️ Sistem şu an hazır değil (veritabanı kurulumu eksik).\n"
                "Yöneticiye bildirildi — lütfen daha sonra tekrar deneyin."
            )
            if str(user_id) == self.admin_chat_id:
                await update.message.reply_text(
                    "👨‍💻 Admin notu: `bot_users` tablosu bulunamadı.\n"
                    "Supabase → SQL Editor → config/supabase_schema.sql içindeki "
                    "bot_users bölümünü çalıştırın.",
                )
            return ConversationHandler.END
        if bot_user:
            context.user_data["bot_username"] = bot_user["username"]
            self._init_collection(context)
            await update.message.reply_text(WELCOME_TEXT, parse_mode="Markdown")
            return COLLECTING

        # Portal kullanıcısı mı? (can_use_telegram=true ve telegram_user_id eşleşiyorsa)
        try:
            portal_user = await self.orchestrator.db.get_portal_user_by_telegram(user_id)
        except Exception:
            portal_user = None

        if portal_user:
            context.user_data["bot_username"] = portal_user["email"]
            context.user_data["portal_user_id"] = portal_user["id"]
            self._init_collection(context)
            await update.message.reply_text(
                f"👋 Merhaba! Portal hesabınızla bağlısınız.\n\n" + WELCOME_TEXT,
                parse_mode="Markdown"
            )
            return COLLECTING

        context.user_data["auth_attempts"] = 0
        await update.message.reply_text(
            "🔐 Bu bot yalnızca yetkili kullanıcılara açıktır.\n\n"
            "Lütfen *kullanıcı adınızı* yazın:",
            parse_mode="Markdown"
        )
        return AUTH_USERNAME

    async def auth_username(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        context.user_data["auth_username"] = update.message.text.strip()
        await update.message.reply_text("🔑 Şimdi *parolanızı* yazın:", parse_mode="Markdown")
        return AUTH_PASSWORD

    async def auth_password(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        password = update.message.text
        username = context.user_data.get("auth_username", "")

        # Parola sohbette kalmasın
        try:
            await update.message.delete()
        except Exception:
            pass

        bot_user = await self.orchestrator.db.get_bot_user(username)
        if bot_user and verify_password(password, bot_user["password_hash"]):
            user_id = str(update.effective_user.id)
            await self.orchestrator.db.bind_bot_user_telegram(username, user_id)
            context.user_data["bot_username"] = username
            self._init_collection(context)
            await update.effective_chat.send_message(
                f"✅ Hoş geldiniz, *{username}*! Girişiniz bu Telegram hesabına bağlandı — "
                f"bir daha parola sorulmayacak.",
                parse_mode="Markdown"
            )
            await update.effective_chat.send_message(WELCOME_TEXT, parse_mode="Markdown")
            return COLLECTING

        context.user_data["auth_attempts"] = context.user_data.get("auth_attempts", 0) + 1
        if context.user_data["auth_attempts"] >= MAX_AUTH_ATTEMPTS:
            await update.effective_chat.send_message(
                "⛔ Çok fazla hatalı deneme. Daha sonra /start ile tekrar deneyin."
            )
            return ConversationHandler.END

        await update.effective_chat.send_message(
            "❌ Kullanıcı adı veya parola hatalı.\n\nKullanıcı adınızı tekrar yazın:"
        )
        return AUTH_USERNAME

    async def receive_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Fotoğraf alır ve geçici klasöre kaydeder."""
        photo = update.message.photo[-1]  # En yüksek çözünürlük
        user_id = str(update.effective_user.id)

        user_dir = self.downloads_dir / user_id
        user_dir.mkdir(exist_ok=True)

        file = await context.bot.get_file(photo.file_id)
        path = str(user_dir / f"photo_{photo.file_id}.jpg")
        await file.download_to_drive(path)

        context.user_data.setdefault("photos", []).append(path)
        count = len(context.user_data["photos"])
        await update.message.reply_text(f"📸 {count} fotoğraf alındı.")
        return COLLECTING

    async def receive_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Sesli mesajı alır ve .ogg olarak kaydeder."""
        voice = update.message.voice
        user_id = str(update.effective_user.id)

        user_dir = self.downloads_dir / user_id
        user_dir.mkdir(exist_ok=True)

        file = await context.bot.get_file(voice.file_id)
        path = str(user_dir / f"voice_{voice.file_id}.ogg")
        await file.download_to_drive(path)

        context.user_data["voice_path"] = path
        await update.message.reply_text("🎤 Sesli mesaj alındı.")
        return COLLECTING

    async def receive_text(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Metin açıklamasını alır."""
        text = update.message.text
        context.user_data["description"] = (
            context.user_data.get("description", "") + " " + text
        ).strip()
        await update.message.reply_text(COLLECTING_TEXT)
        return COLLECTING

    async def submit(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Bilgi toplamayı bitirir, logo sorar."""
        photos = context.user_data.get("photos", [])
        voice_path = context.user_data.get("voice_path")
        description = context.user_data.get("description", "")

        if not photos and not voice_path and not description:
            await update.message.reply_text(
                "⚠️ Lütfen önce fotoğraf veya açıklama gönderin."
            )
            return COLLECTING

        keyboard = [
            [InlineKeyboardButton("🖼 Logo fotoğrafı gönder", callback_data="logo_upload")],
            [InlineKeyboardButton("🤖 Yapay zeka logo tasarlasın", callback_data="logo_ai")],
            [InlineKeyboardButton("⏭ Logo istemiyorum", callback_data="logo_skip")],
        ]
        await update.message.reply_text(
            "🎨 *Logo tercihiniz nedir?*\n\n"
            "Logo web sitenizin üst kısmında görünür.\n\n"
            "• Kendi logonuzu yükleyin\n"
            "• Yapay zeka sizin için bir logo tasarlasın\n"
            "• Sadece salon adı görünsün",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return ASKING_LOGO

    async def handle_logo_choice(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Logo tercihini işler."""
        query = update.callback_query
        await query.answer()
        choice = query.data

        if choice == "logo_upload":
            await query.edit_message_text(
                "📤 Lütfen logo fotoğrafınızı gönderin.\n"
                "(PNG veya JPG, şeffaf arka plan tercih edilir)"
            )
            return ASKING_LOGO

        if choice == "logo_ai":
            context.user_data["logo_mode"] = "ai"
            await query.edit_message_text("🤖 Yapay zeka logo oluşturacak — harika!")
        else:
            context.user_data["logo_mode"] = "skip"
            await query.edit_message_text("✅ Anlaşıldı, logo olmadan devam ediyoruz.")

        return await self._ask_domain(update, context, via_query=True)

    async def receive_logo_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Logo fotoğrafını alır ve kaydeder."""
        photo = update.message.photo[-1]
        user_id = str(update.effective_user.id)
        user_dir = self.downloads_dir / user_id
        user_dir.mkdir(exist_ok=True)

        file = await context.bot.get_file(photo.file_id)
        path = str(user_dir / f"logo_{photo.file_id}.png")
        await file.download_to_drive(path)

        context.user_data["logo_path"] = path
        context.user_data["logo_mode"] = "upload"
        await update.message.reply_text("✅ Logo alındı!")
        return await self._ask_domain(update, context, via_query=False)

    async def _ask_domain(self, update, context, via_query: bool = False) -> int:
        keyboard = [
            [InlineKeyboardButton("🆓 Ücretsiz subdomain", callback_data="subdomain")],
            [InlineKeyboardButton("💳 Kendi domain adresim", callback_data="own_domain")],
        ]
        if via_query:
            await update.callback_query.message.reply_text(
                DOMAIN_PREF_TEXT, parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        else:
            await update.message.reply_text(
                DOMAIN_PREF_TEXT, parse_mode="Markdown",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
        return ASKING_DOMAIN_PREF

    async def _start_pipeline(self, context: ContextTypes.DEFAULT_TYPE, user, domain_preference: str) -> None:
        """Toplanan girdilerle pipeline'ı arka planda başlatır."""
        photos = context.user_data.get("photos", [])
        voice_path = context.user_data.get("voice_path")
        description = context.user_data.get("description", "")
        logo_path = context.user_data.get("logo_path")
        logo_mode = context.user_data.get("logo_mode", "skip")

        all_inputs = photos.copy()
        if voice_path:
            all_inputs.append(voice_path)

        # Logo path'i ayrı raw_photo_paths'a eklemek yerine extracted_info'ya koy
        extra_info: dict = {}
        if logo_path:
            extra_info["logo_photo_path"] = logo_path
        if logo_mode == "ai":
            extra_info["logo_generate_ai"] = True

        # Kullanıcı kayıtlı bir partner ise projeyi ona atfet (komisyon takibi için)
        partner = await self.orchestrator.db.get_partner(str(user.id))

        project = SalonProject(
            telegram_user_id=str(user.id),
            telegram_username=user.username or "",
            raw_photo_paths=all_inputs,
            raw_description=description,
            domain_preference=domain_preference,
            partner_telegram_id=str(user.id) if partner else "",
            extracted_info=extra_info,
        )

        context.application.create_task(self.orchestrator.run(project))
        context.user_data.clear()

    async def handle_domain_preference(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Domain tercihine göre pipeline'ı başlatır veya telefon doğrulaması ister."""
        query = update.callback_query
        await query.answer()
        domain_preference = query.data  # "subdomain" or "own_domain"

        if domain_preference == "own_domain":
            # Ücretli işlem — Telegram'ın doğruladığı telefon numarası istenir
            await query.edit_message_text("💳 Seçim: Kendi domain adresiniz")
            keyboard = ReplyKeyboardMarkup(
                [[KeyboardButton("📱 Telefon numaramı doğrula", request_contact=True)]],
                one_time_keyboard=True, resize_keyboard=True
            )
            await update.effective_chat.send_message(
                "🔐 Domain satın alımı ücretli bir işlem olduğu için telefon doğrulaması "
                "gerekiyor.\n\nLütfen aşağıdaki butona basarak numaranızı paylaşın "
                "(Telegram, numaranın size ait olduğunu garanti eder):",
                reply_markup=keyboard
            )
            return ASKING_PHONE_VERIFY

        await query.edit_message_text(
            "✅ Seçim: 🆓 Ücretsiz subdomain\n\n🚀 İşlem başladı! Birkaç dakika içinde bilgilendireceğim."
        )
        await self._start_pipeline(context, update.effective_user, "subdomain")
        return ConversationHandler.END

    async def handle_phone_verification(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Kendi domain seçen kullanıcının telefon doğrulamasını işler."""
        contact = update.message.contact
        user = update.effective_user

        if not contact or contact.user_id != user.id:
            await update.message.reply_text(
                "⚠️ Lütfen butonu kullanarak *kendi* numaranızı paylaşın.",
                parse_mode="Markdown"
            )
            return ASKING_PHONE_VERIFY

        username = context.user_data.get("bot_username", "")
        bot_user = await self.orchestrator.db.get_bot_user(username) if username else None

        # Kayıtlı numara varsa eşleşme kontrolü, yoksa numara kaydedilir
        if bot_user and not phones_match(contact.phone_number, bot_user.get("phone", "")):
            await update.message.reply_text(
                "⛔ Paylaşılan numara, hesabınıza kayıtlı numarayla eşleşmiyor. "
                "İşlem güvenlik nedeniyle durduruldu — yöneticiyle iletişime geçin.",
                reply_markup=ReplyKeyboardRemove()
            )
            context.user_data.clear()
            return ConversationHandler.END

        if username:
            await self.orchestrator.db.update_bot_user_phone(username, contact.phone_number)

        await update.message.reply_text(
            f"✅ Telefon doğrulandı: {contact.phone_number}\n\n"
            f"🚀 İşlem başladı! Domain seçenekleri hazır olunca size soracağım.",
            reply_markup=ReplyKeyboardRemove()
        )
        await self._start_pipeline(context, user, "own_domain")
        return ConversationHandler.END

    async def handle_template_confirmation(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Önerilen template'i onaylama / listeden seçme akışını işler."""
        query = update.callback_query
        await query.answer()
        data = query.data
        user_id = str(update.effective_user.id)

        projects = await self.orchestrator.db.get_projects_by_user(user_id)
        waiting = next(
            (p for p in projects if p.status == "waiting_user" and p.current_step == "template_confirmation"),
            None
        )
        if not waiting:
            await query.edit_message_text("⚠️ Bu işlem artık geçerli değil.")
            return

        if data == "tpl_browse":
            keyboard = [
                [InlineKeyboardButton(
                    f"{TEMPLATE_CATALOG[t]['name']} ({t})", callback_data=f"tpl_select:{t}"
                )]
                for t in TEMPLATE_ORDER
            ]
            await query.edit_message_text(
                "🎨 Lütfen 15 tasarımdan birini seçin:",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
            return

        if data.startswith("tpl_accept:") or data.startswith("tpl_select:"):
            template_id = data.split(":", 1)[1]
            catalog = TEMPLATE_CATALOG.get(template_id, {})
            await query.edit_message_text(
                f"✅ Seçilen tasarım: *{catalog.get('name', template_id)}*\n\n"
                f"🚀 Site oluşturuluyor...",
                parse_mode="Markdown"
            )
            context.application.create_task(
                self.orchestrator.resume_after_template_confirmation(waiting.project_id, template_id)
            )

    async def handle_domain_selection(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Kullanıcının bekleyen sorulara (domain seçimi / iletişim bilgisi) cevabını işler."""
        text = update.message.text.strip()
        user_id = str(update.effective_user.id)

        projects = await self.orchestrator.db.get_projects_by_user(user_id)

        # Önce aktif pipeline'ı bloklayan "waiting_user" projesine bak
        waiting = next((p for p in projects if p.status == "waiting_user"), None)
        if not waiting:
            # Pipeline bitti, iletişim bilgisi bekleyen proje var mı?
            awaiting_contact = next((p for p in projects if p.current_step == "awaiting_contact"), None)
            if awaiting_contact:
                await self._save_contact_info(update, awaiting_contact, text)
            return

        if waiting.current_step == "subdomain_conflict":
            await update.message.reply_text("🔎 Kontrol ediliyor...")
            context.application.create_task(
                self.orchestrator.resume_after_subdomain_conflict(waiting.project_id, text)
            )
            return

        if waiting.current_step == "domain_awaiting_selection":
            available = [o.name for o in waiting.domain_alternatives if o.available]
            if text.isdigit() and 1 <= int(text) <= len(available):
                selected = available[int(text) - 1]
            else:
                selected = text

            await update.message.reply_text(f"✅ `{selected}` seçildi. Satın alma işlemi başlıyor...")
            context.application.create_task(
                self.orchestrator.resume_after_domain_selection(waiting.project_id, selected)
            )

    async def _save_contact_info(self, update: Update, project, text: str) -> None:
        """İş bitiminde istenen iletişim bilgilerini ayrıştırır ve kaydeder."""
        info = parse_contact_text(text)

        if not info["phone"] and not info["email"]:
            await update.message.reply_text(
                "⚠️ Bir telefon numarası veya e-posta adresi bulamadım.\n"
                "Lütfen şu formatta yazın: `İsim, +49 170 1234567, mail@adres.de`",
                parse_mode="Markdown"
            )
            return

        project.contact_name = info["name"] or project.contact_name
        project.contact_phone = info["phone"]
        project.contact_email = info["email"]
        project.contact_consent_at = datetime.now(timezone.utc)
        project.current_step = "done"
        await self.orchestrator.db.save_project(project)

        summary = []
        if info["name"]:
            summary.append(f"👤 {info['name']}")
        if info["phone"]:
            summary.append(f"📞 {info['phone']}")
        if info["email"]:
            summary.append(f"📧 {info['email']}")

        await update.message.reply_text(
            "✅ Teşekkürler, bilgileriniz kaydedildi!\n\n"
            + "\n".join(summary)
            + "\n\nSizinle WhatsApp veya e-posta üzerinden iletişimde olacağız. 🤝"
        )

    # ── Değişiklik akışı (/degisiklik) ───────────────────────────────────────

    async def change_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Yayındaki sitelerden birini seçtirip değişiklik talebini alır."""
        user_id = str(update.effective_user.id)

        bot_user = await self.orchestrator.db.get_bot_user_by_telegram(user_id)
        if not bot_user:
            await update.message.reply_text("🔐 Önce /start ile giriş yapmalısınız.")
            return ConversationHandler.END

        projects = await self.orchestrator.db.get_projects_by_user(user_id)
        completed = [p for p in projects if p.status == "completed" and p.live_url]
        if not completed:
            await update.message.reply_text("Henüz yayında bir siteniz yok.")
            return ConversationHandler.END

        keyboard = [
            [InlineKeyboardButton(
                f"{p.salon_name or 'İsimsiz'} ({p.purchased_domain or p.live_url})",
                callback_data=p.project_id
            )]
            for p in completed[:5]
        ]
        await update.message.reply_text(
            "🛠 Hangi sitenizde değişiklik yapmak istiyorsunuz?",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return CHANGE_SELECT_PROJECT

    async def change_select_project(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        query = update.callback_query
        await query.answer()
        context.user_data["change_project_id"] = query.data
        context.user_data["change_photos"] = []

        await query.edit_message_text(
            "✏️ Ne değiştirmek istediğinizi yazın. Örnekler:\n\n"
            "• _Pazartesi günleri de açığız, 12:00-22:00_\n"
            "• _Telefon numarası değişti: 030 9876543_\n"
            "• _Menüye ekle: Pizza Funghi 11,90 €_\n"
            "• _Hakkımızda metnini daha samimi yap_\n\n"
            "📸 Siteye *yeni fotoğraf* eklemek için fotoğrafları da gönderebilirsiniz "
            "(açıklamayı fotoğrafın altına yazın veya ayrı mesaj olarak; "
            "sadece fotoğraf ekleyecekseniz sonunda /gonder yazın).",
            parse_mode="Markdown"
        )
        return CHANGE_DESCRIBE

    async def change_receive_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Değişiklik akışında siteye eklenecek yeni fotoğrafları toplar."""
        photo = update.message.photo[-1]
        user_id = str(update.effective_user.id)

        user_dir = self.downloads_dir / user_id
        user_dir.mkdir(exist_ok=True)

        file = await context.bot.get_file(photo.file_id)
        path = str(user_dir / f"change_{photo.file_id}.jpg")
        await file.download_to_drive(path)
        context.user_data.setdefault("change_photos", []).append(path)

        # Fotoğrafın altına açıklama yazıldıysa hemen işleme al
        caption = (update.message.caption or "").strip()
        if caption:
            return await self._submit_change(update, context, caption)

        count = len(context.user_data["change_photos"])
        await update.message.reply_text(
            f"📸 {count} fotoğraf alındı. Başka fotoğraf ekleyebilir, değişiklik "
            f"açıklaması yazabilir veya sadece fotoğrafları eklemek için /gonder yazabilirsiniz."
        )
        return CHANGE_DESCRIBE

    async def change_photos_only(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Açıklama olmadan, sadece yeni fotoğraflarla güncelleme (/gonder)."""
        if not context.user_data.get("change_photos"):
            await update.message.reply_text("⚠️ Önce fotoğraf gönderin veya değişikliği yazın.")
            return CHANGE_DESCRIBE
        return await self._submit_change(update, context, "")

    async def change_describe(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        return await self._submit_change(update, context, update.message.text.strip())

    async def _submit_change(self, update: Update, context: ContextTypes.DEFAULT_TYPE, change_request: str) -> int:
        project_id = context.user_data.pop("change_project_id", None)
        new_photos = context.user_data.pop("change_photos", [])
        if not project_id:
            return ConversationHandler.END

        parts = []
        if change_request:
            parts.append("değişikliğiniz uygulanıyor")
        if new_photos:
            parts.append(f"{len(new_photos)} yeni fotoğraf işleniyor")

        await update.message.reply_text(
            f"🔄 {' ve '.join(parts).capitalize()}, site yeniden yayınlanıyor — "
            f"birkaç dakika içinde haber vereceğim."
        )
        context.application.create_task(
            self.orchestrator.run_update(project_id, change_request, new_photos=new_photos)
        )
        context.user_data.clear()
        return ConversationHandler.END

    # ── Kullanıcı yönetimi — yalnızca admin ──────────────────────────────────

    async def add_user_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/kullanici_ekle <kullanici_adi> <parola> [telefon]"""
        if str(update.effective_user.id) != self.admin_chat_id:
            return

        args = context.args or []
        if len(args) < 2:
            await update.message.reply_text(
                "Kullanım: `/kullanici_ekle <kullanici_adi> <parola> [telefon]`\n"
                "Örnek: `/kullanici_ekle mehmet Gizli123 +491701234567`",
                parse_mode="Markdown"
            )
            return

        username, password = args[0], args[1]
        phone = args[2] if len(args) > 2 else ""

        await self.orchestrator.db.upsert_bot_user(username, hash_password(password), phone)

        # Parola içeren komut mesajını sohbetten sil
        try:
            await update.message.delete()
        except Exception:
            pass

        await update.effective_chat.send_message(
            f"✅ Kullanıcı eklendi: *{username}*"
            + (f" (📱 {phone})" if phone else "")
            + "\nBu kişi artık /start ile giriş yapabilir.",
            parse_mode="Markdown"
        )

    async def list_users_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/kullanicilar — kayıtlı bot kullanıcılarını listeler."""
        if str(update.effective_user.id) != self.admin_chat_id:
            return

        users = await self.orchestrator.db.list_bot_users()
        if not users:
            await update.message.reply_text("Henüz kayıtlı kullanıcı yok.")
            return

        msg = "👥 *Kayıtlı kullanıcılar:*\n\n"
        for u in users:
            bound = "🔗" if u.get("telegram_user_id") else "⚪"
            active = "✅" if u.get("is_active") else "⛔"
            msg += f"{active} *{u['username']}* {bound}"
            if u.get("phone"):
                msg += f" 📱 {u['phone']}"
            msg += "\n"

        await update.message.reply_text(msg, parse_mode="Markdown")

    # ── Partner (bayilik) komutları — yalnızca admin ─────────────────────────

    async def add_partner_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/partner_ekle <telegram_id> <isim> [pay_yüzdesi]"""
        if str(update.effective_user.id) != self.admin_chat_id:
            return

        args = context.args or []
        if len(args) < 2:
            await update.message.reply_text(
                "Kullanım: `/partner_ekle <telegram_id> <isim> [pay_yüzdesi]`\n"
                "Örnek: `/partner_ekle 123456789 Mehmet 25`",
                parse_mode="Markdown"
            )
            return

        telegram_id, name = args[0], args[1]
        try:
            rate = float(args[2]) if len(args) > 2 else 20.0
        except ValueError:
            await update.message.reply_text("⚠️ Pay yüzdesi sayı olmalı, örn: 25")
            return

        await self.orchestrator.db.add_partner(telegram_id, name, rate)
        await update.message.reply_text(
            f"✅ Partner eklendi: *{name}* (ID: `{telegram_id}`, pay: %{rate:g})\n"
            f"Bu kişi artık bota /start yazarak kendi müşterileri için site oluşturabilir.",
            parse_mode="Markdown"
        )

    async def list_partners_cmd(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """/partnerler — kayıtlı partnerleri ve tamamlanan site sayılarını listeler."""
        if str(update.effective_user.id) != self.admin_chat_id:
            return

        partners = await self.orchestrator.db.list_partners()
        if not partners:
            await update.message.reply_text("Henüz kayıtlı partner yok.")
            return

        msg = "🤝 *Partnerler:*\n\n"
        for p in partners:
            count = await self.orchestrator.db.count_completed_projects_by_partner(p["telegram_user_id"])
            active = "✅" if p.get("is_active") else "⏸"
            msg += (
                f"{active} *{p['name']}* — ID: `{p['telegram_user_id']}`\n"
                f"   Pay: %{p.get('commission_rate', 0):g} | Tamamlanan site: {count}\n\n"
            )

        await update.message.reply_text(msg, parse_mode="Markdown")

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Kullanıcının aktif projelerini listeler."""
        user_id = str(update.effective_user.id)
        projects = await self.orchestrator.db.get_projects_by_user(user_id)

        if not projects:
            await update.message.reply_text("Henüz bir projeniz yok.")
            return

        msg = "📋 *Projeleriniz:*\n\n"
        for p in projects[:5]:
            status_emoji = {"completed": "✅", "in_progress": "⏳", "failed": "❌", "waiting_user": "⏸"}.get(p.status, "❓")
            msg += f"{status_emoji} *{p.salon_name or 'Bilinmiyor'}*\n"
            if p.live_url:
                msg += f"   🔗 {p.live_url}\n"
            msg += f"   Durum: {p.current_step}\n\n"

        await update.message.reply_text(msg, parse_mode="Markdown")

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Aktif akışı iptal eder (/iptal veya /cancel)."""
        context.user_data.clear()
        await update.message.reply_text(
            "❌ İşlem iptal edildi.\n\n"
            "🆕 Yeni site için: /start\n"
            "🛠 Mevcut sitede değişiklik için: /degisiklik",
            reply_markup=ReplyKeyboardRemove()
        )
        return ConversationHandler.END

    async def _redirect_to_change(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
        """Site oluşturma akışının ortasında /degisiklik yazılırsa akışı kapatıp yönlendirir."""
        context.user_data.clear()
        await update.message.reply_text(
            "ℹ️ Site oluşturma işlemi iptal edildi.\n"
            "Şimdi /degisiklik komutunu tekrar yazarak değişiklik akışını başlatabilirsiniz."
        )
        return ConversationHandler.END

    async def _error_handler(self, update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Yakalanmamış hataları loglar ve kullanıcıyı sessiz bırakmaz."""
        logger.error("İşlenmeyen hata:", exc_info=context.error)
        if isinstance(update, Update) and update.effective_chat:
            try:
                await update.effective_chat.send_message(
                    "⚠️ Beklenmeyen bir hata oluştu. Lütfen /start ile tekrar deneyin."
                )
            except Exception:
                pass

    def build_app(self) -> Application:
        app = Application.builder().token(self.token).build()
        app.add_error_handler(self._error_handler)

        conv_handler = ConversationHandler(
            entry_points=[CommandHandler("start", self.start)],
            states={
                AUTH_USERNAME: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.auth_username),
                ],
                AUTH_PASSWORD: [
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.auth_password),
                ],
                COLLECTING: [
                    MessageHandler(filters.PHOTO, self.receive_photo),
                    MessageHandler(filters.VOICE, self.receive_voice),
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.receive_text),
                    CommandHandler("gonder", self.submit),
                    CommandHandler("senden", self.submit),
                ],
                ASKING_LOGO: [
                    CallbackQueryHandler(self.handle_logo_choice),
                    MessageHandler(filters.PHOTO, self.receive_logo_photo),
                ],
                ASKING_DOMAIN_PREF: [
                    CallbackQueryHandler(self.handle_domain_preference),
                ],
                ASKING_PHONE_VERIFY: [
                    MessageHandler(filters.CONTACT, self.handle_phone_verification),
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_phone_verification),
                ],
            },
            fallbacks=[
                CommandHandler("start", self.start),
                CommandHandler("iptal", self.cancel),
                CommandHandler("cancel", self.cancel),
                # Akışın ortasında /degisiklik yazılırsa: bu akışı kapat, yönlendir
                CommandHandler("degisiklik", self._redirect_to_change),
                CommandHandler("duzenle", self._redirect_to_change),
            ],
        )

        change_handler = ConversationHandler(
            entry_points=[
                CommandHandler("degisiklik", self.change_start),
                CommandHandler("duzenle", self.change_start),
            ],
            states={
                CHANGE_SELECT_PROJECT: [
                    CallbackQueryHandler(self.change_select_project),
                ],
                CHANGE_DESCRIBE: [
                    MessageHandler(filters.PHOTO, self.change_receive_photo),
                    CommandHandler("gonder", self.change_photos_only),
                    MessageHandler(filters.TEXT & ~filters.COMMAND, self.change_describe),
                ],
            },
            fallbacks=[
                CommandHandler("start", self.start),
                CommandHandler("iptal", self.cancel),
                CommandHandler("cancel", self.cancel),
            ],
        )

        app.add_handler(conv_handler)
        app.add_handler(change_handler)
        app.add_handler(CommandHandler("durum", self.status))
        app.add_handler(CommandHandler("status", self.status))
        app.add_handler(CommandHandler("kullanici_ekle", self.add_user_cmd))
        app.add_handler(CommandHandler("kullanicilar", self.list_users_cmd))
        app.add_handler(CommandHandler("partner_ekle", self.add_partner_cmd))
        app.add_handler(CommandHandler("partnerler", self.list_partners_cmd))
        app.add_handler(CallbackQueryHandler(self.handle_template_confirmation, pattern=r"^tpl_"))
        app.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND, self.handle_domain_selection
        ))

        return app

    def run(self) -> None:
        app = self.build_app()
        logger.info("Telegram Bot başlatıldı...")
        app.run_polling(drop_pending_updates=True)
