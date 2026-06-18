"""
Orchestrator — Ana koordinatör
Görev: Agent'ları sırayla çalıştır, hata durumunda yeniden dene veya geri dön, durumu Supabase'e yaz.
"""

import logging
import re
from pathlib import Path
from typing import Optional

from telegram import InlineKeyboardButton, InlineKeyboardMarkup

from models.state import SalonProject, SalonProject as RestaurantProject
from models.template_catalog import TEMPLATE_CATALOG, TEMPLATE_ORDER
from agents.input_agent import InputAgent
from agents.image_agent import ImageAgent
from agents.content_agent import ContentAgent
from agents.assembly_agent import AssemblyAgent
from agents.domain_agent import DomainAgent
from agents.deploy_agent import DeployAgent
from utils.supabase_client import SupabaseClient
from utils.notifications import NotificationService

logger = logging.getLogger(__name__)

MAX_RETRIES = 2

CONTACT_REQUEST_TEXT = (
    "📇 *Son bir adım!*\n\n"
    "Destek, yenileme ve size özel fırsatlar için iletişim bilgilerinizi "
    "tek mesajda yazar mısınız?\n\n"
    "Örnek: `Ahmet Yılmaz, +49 170 1234567, ahmet@mail.de`\n\n"
    "_Bilgileriniz yalnızca sizinle iletişim (WhatsApp/e-posta) için kullanılır, "
    "üçüncü kişilerle paylaşılmaz (DSGVO). Dilediğiniz zaman silinmesini "
    "talep edebilirsiniz._"
)


class Orchestrator:
    def __init__(
        self,
        input_agent: InputAgent,
        image_agent: ImageAgent,
        content_agent: ContentAgent,
        assembly_agent: AssemblyAgent,
        domain_agent: DomainAgent,
        deploy_agent: DeployAgent,
        db: SupabaseClient,
        notifier: NotificationService,
        supabase_url: str,
        supabase_anon_key: str,
    ):
        self.input_agent = input_agent
        self.image_agent = image_agent
        self.content_agent = content_agent
        self.assembly_agent = assembly_agent
        self.domain_agent = domain_agent
        self.deploy_agent = deploy_agent
        self.db = db
        self.notifier = notifier
        self.supabase_url = supabase_url
        self.supabase_anon_key = supabase_anon_key

    async def _run_step(self, project: RestaurantProject, step_name: str, agent_fn) -> RestaurantProject:
        """Bir agent adımını çalıştır, hata varsa MAX_RETRIES kadar tekrar dene."""
        for attempt in range(MAX_RETRIES + 1):
            try:
                project = await agent_fn(project)
                if project.status != "failed":
                    await self.db.save_project(project)
                    return project
                if attempt < MAX_RETRIES:
                    logger.warning(f"{step_name} başarısız (deneme {attempt+1}), yeniden deneniyor...")
                    project.errors.clear()
                    project.status = "in_progress"
            except Exception as e:
                logger.error(f"{step_name} exception (deneme {attempt+1}): {e}")
                project.fail(str(e))
                if attempt < MAX_RETRIES:
                    project.errors.clear()
                    project.status = "in_progress"

        last_error = project.errors[-1] if project.errors else "Bilinmeyen hata"
        await self.notifier.notify_admin(
            f"❌ {step_name} {MAX_RETRIES + 1} denemede başarısız oldu.\n"
            f"Proje: {project.project_id}\n"
            f"Hata: {last_error}"
        )
        return project

    def _extract_city(self, address: str) -> str:
        """Alman adresinden şehir adını çıkarır: 'Musterstr. 1, 12345 München' → 'München'"""
        m = re.search(r'\b\d{5}\s+([A-ZÄÖÜ][a-zäöüß-]+(?:\s+[A-ZÄÖÜ][a-zäöüß-]+)*)', address)
        if m:
            return m.group(1)
        parts = [p.strip() for p in address.split(",")]
        return parts[-1] if parts else ""

    async def _update_portal_fields(self, project: RestaurantProject) -> None:
        """Deployment sonrası portalda görünmesi için salon_projects'i günceller."""
        address = project.extracted_info.get("address", "") or project.content.address or ""
        city = self._extract_city(address)

        logo_url = ""
        cover_photo_url = ""
        for pi in project.processed_images:
            filename = Path(pi.processed_path).name
            if pi.category == "logo" and not logo_url:
                logo_url = f"{project.live_url}/images/{filename}"
            if pi.category == "hero" and not cover_photo_url:
                cover_photo_url = f"{project.live_url}/images/{filename}"

        await self.db.update_portal_fields(
            project_id=project.project_id,
            city=city,
            logo_url=logo_url,
            cover_photo_url=cover_photo_url,
        )

    async def _request_contact_info(self, project: RestaurantProject) -> None:
        """İş tamamlandıktan sonra kullanıcıdan iletişim bilgilerini ister.

        Cevap, bot'un genel metin yönlendiricisi tarafından yakalanır
        (current_step == "awaiting_contact").
        """
        project.current_step = "awaiting_contact"
        await self.db.save_project(project)
        await self.notifier.notify_telegram(project.telegram_user_id, CONTACT_REQUEST_TEXT)

    async def run(self, project: RestaurantProject) -> RestaurantProject:
        """Tüm pipeline'ı sırayla çalıştırır."""
        logger.info(f"Pipeline başladı: {project.project_id}")
        await self.db.save_project(project)

        # Agent 1: Input Processing
        project = await self._run_step(project, "InputAgent",
            self.input_agent.process)
        if project.status == "failed":
            return project

        # Önerilen template için kullanıcı onayı bekleniyor
        project.status = "waiting_user"
        project.current_step = "template_confirmation"
        await self.db.save_project(project)

        catalog = TEMPLATE_CATALOG.get(project.template_id, {})
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("✅ Bu tasarımı kullan", callback_data=f"tpl_accept:{project.template_id}")],
            [InlineKeyboardButton("🔄 Farklı bir tasarım seç", callback_data="tpl_browse")],
        ])
        await self.notifier.notify_telegram_with_keyboard(
            project.telegram_user_id,
            f"✅ Bilgiler alındı. Salon: *{project.salon_name}*\n\n"
            f"🎨 Önerilen tasarım: *{catalog.get('name', project.template_id)}*\n"
            f"_{catalog.get('desc', '')}_\n\n"
            f"Bu tasarımla devam edelim mi?",
            keyboard
        )
        return project  # Kullanıcı onayı bekleniyor

    async def continue_after_template(self, project: RestaurantProject) -> RestaurantProject:
        """Template onaylandıktan sonra pipeline'ın kalanını çalıştırır."""
        await self.notifier.notify_telegram(
            project.telegram_user_id,
            f"✅ Template: `{project.template_id}`\n"
            f"Görseller işleniyor..."
        )

        # Agent 2: Image Processing
        project = await self._run_step(project, "ImageAgent",
            self.image_agent.process)
        if project.status == "failed":
            return project

        await self.notifier.notify_telegram(
            project.telegram_user_id,
            f"🖼 {len(project.processed_images)} görsel hazırlandı. İçerik yazılıyor..."
        )

        # Agent 3: Content Writing
        project = await self._run_step(project, "ContentAgent",
            self.content_agent.process)
        if project.status == "failed":
            return project

        await self.notifier.notify_telegram(
            project.telegram_user_id,
            "✍️ Metinler hazırlandı. Site inşa ediliyor..."
        )

        # Agent 4: Website Assembly
        project = await self._run_step(project, "AssemblyAgent",
            self.assembly_agent.process)
        if project.status == "failed":
            return project

        # Agent 5: Domain Check (kullanıcı seçimi gerekebilir)
        async def _check_domain(p):
            return await self.domain_agent.process(p, self.db)

        project = await self._run_step(project, "DomainAgent", _check_domain)

        if project.domain_preference == "subdomain" and project.purchased_domain:
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"🌐 Web siteniz şu adreste yayınlanacak: `{project.purchased_domain}`\n"
                f"Yayına alınıyor..."
            )

        if project.status == "waiting_user":
            if project.current_step == "subdomain_conflict":
                await self.notifier.notify_telegram(
                    project.telegram_user_id,
                    f"⚠️ Bu isimle bir web sitesi zaten mevcut.\n\n"
                    f"🆕 Önerilen adres: `{project.desired_domain}`\n\n"
                    f"Kabul etmek için *evet* yazın, ya da farklı bir restoran adı/isim önerin."
                )
                await self.db.save_project(project)
                return project  # Kullanıcı cevabı bekleniyor

            available = [o for o in project.domain_alternatives if o.available]
            msg = f"🌐 *Domain seçimi gerekiyor*\n\nMüsait domainler:\n"
            for i, opt in enumerate(available[:5], 1):
                msg += f"{i}. `{opt.name}`\n"
            msg += "\nBir numara yazın veya başka bir domain önerin."

            await self.notifier.notify_telegram(project.telegram_user_id, msg)
            await self.db.save_project(project)
            return project  # Kullanıcı cevabı bekleniyor

        if project.status == "failed":
            return project

        # Agent 6: Deploy
        async def _deploy(p):
            return await self.deploy_agent.process(p, self.supabase_url, self.supabase_anon_key)

        project = await self._run_step(project, "DeployAgent", _deploy)
        if project.status == "failed":
            return project

        # Tamamlandı
        await self.db.save_project(project)
        await self._update_portal_fields(project)
        admin_key = project.extracted_info.get("admin_panel_key", "")
        admin_info = ""
        if admin_key:
            admin_info = (
                f"📊 Admin panel: {project.live_url}/admin\n"
                f"🔑 Panel şifresi: `{admin_key}`\n"
                f"(Rezervasyon ayarları ve doğrulama yöntemi panelden yönetilir.)\n\n"
            )
        await self.notifier.notify_telegram(
            project.telegram_user_id,
            f"🎉 *Site yayında!*\n\n"
            f"🔗 {project.live_url}\n\n"
            f"{admin_info}"
        )
        await self.notifier.send_completion_email(project)
        logger.info(f"Pipeline tamamlandı: {project.live_url}")
        await self._request_contact_info(project)
        return project

    async def resume_after_template_confirmation(
        self, project_id: str, template_id: str
    ) -> Optional[RestaurantProject]:
        """Kullanıcı tasarımı onayladıktan/seçtikten sonra pipeline'ı devam ettirir."""
        project = await self.db.get_project(project_id)
        if not project or project.status != "waiting_user" or project.current_step != "template_confirmation":
            return None

        project.template_id = template_id
        project.status = "in_progress"
        await self.db.save_project(project)

        return await self.continue_after_template(project)

    async def resume_after_domain_selection(
        self, project_id: str, selected_domain: str
    ) -> Optional[RestaurantProject]:
        """Kullanıcı domain seçtikten sonra pipeline'ı devam ettirir."""
        project = await self.db.get_project(project_id)
        if not project or project.status != "waiting_user":
            return None

        project.purchased_domain = selected_domain
        project.status = "in_progress"

        # Domain satın al
        async def _check_domain(p):
            return await self.domain_agent.process(p, self.db)

        project = await self._run_step(project, "DomainAgent", _check_domain)
        if project.status == "failed":
            return project

        # Deploy
        async def _deploy(p):
            return await self.deploy_agent.process(p, self.supabase_url, self.supabase_anon_key)

        project = await self._run_step(project, "DeployAgent", _deploy)

        if project.status != "failed":
            await self._update_portal_fields(project)
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"🎉 *Site yayında!*\n\n🔗 {project.live_url}"
            )
            await self.notifier.send_completion_email(project)
            await self._request_contact_info(project)
            return project

        await self.db.save_project(project)
        return project

    async def run_update(
        self, project_id: str, change_request: str,
        new_photos: Optional[list[str]] = None,
    ) -> Optional[RestaurantProject]:
        """Yayındaki bir site için müşterinin değişiklik talebini uygular ve yeniden yayınlar.

        new_photos verilirse görseller yeniden analiz edilip siteye eklenir;
        change_request boşsa içerik revizyonu atlanır (sadece fotoğraf güncellemesi).
        """
        project = await self.db.get_project(project_id)
        if not project or project.status != "completed":
            return None

        project.status = "in_progress"
        project.errors.clear()
        project.retry_count = 0

        # Yeni fotoğraflar geldiyse görsel işleme yeniden çalışır
        if new_photos:
            project.raw_photo_paths = list(project.raw_photo_paths) + list(new_photos)
            project = await self._run_step(project, "ImageAgent",
                self.image_agent.process)
            if project.status == "failed":
                await self.notifier.notify_telegram(
                    project.telegram_user_id,
                    "❌ Yeni fotoğraflar işlenirken bir sorun oluştu, ekibimiz bilgilendirildi."
                )
                return project
            project.status = "in_progress"

        if change_request.strip():
            try:
                project = await self.content_agent.apply_revision(project, change_request)
            except Exception as e:
                logger.error(f"Revizyon hatası: {e}")
                await self.notifier.notify_telegram(
                    project.telegram_user_id,
                    "❌ Değişiklik uygulanırken bir sorun oluştu. Lütfen talebinizi farklı şekilde tekrar yazın."
                )
                return project

        # Site yeniden inşa edilir ve aynı repo'ya push edilir
        project = await self._run_step(project, "AssemblyAgent",
            self.assembly_agent.process)
        if project.status == "failed":
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                "❌ Değişiklik yayına alınamadı, ekibimiz bilgilendirildi."
            )
            return project

        # Yeniden deploy (mevcut Vercel projesi ve domain korunur)
        async def _deploy(p):
            return await self.deploy_agent.process(p, self.supabase_url, self.supabase_anon_key)

        project = await self._run_step(project, "DeployAgent", _deploy)

        if project.status != "failed":
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"✅ *Değişiklikleriniz yayında!*\n\n🔗 {project.live_url}\n"
                f"_(Tarayıcıda eski sürümü görürseniz sayfayı yenileyin.)_"
            )
        else:
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                "❌ Değişiklik yayına alınamadı, ekibimiz bilgilendirildi."
            )

        await self.db.save_project(project)
        return project

    async def run_from_portal(self, project_id: str) -> Optional[RestaurantProject]:
        """Portal formu doldurulmuş projeyi Supabase'den çekip pipeline'ı çalıştırır.

        InputAgent ve template onayı atlanır — form verisi direkt kullanılır.
        """
        # Ham Supabase verisini al (portal'a özgü alanlar dahil)
        result = self.db.client.table("salon_projects").select("*").eq("project_id", project_id).single().execute()
        if not result.data:
            logger.error(f"run_from_portal: proje bulunamadı: {project_id}")
            return None

        raw = result.data
        if raw.get("current_step") != "form_submitted":
            logger.warning(f"run_from_portal: beklenen adım 'form_submitted' değil: {raw.get('current_step')}")
            return None

        project = SalonProject(**raw)

        # Form verisiyle content alanını ön doldur (ContentAgent daha sonra zenginleştirir)
        project.content.salon_name = raw.get("salon_name") or ""
        project.content.address = raw.get("address") or ""
        project.content.phone = raw.get("phone") or ""
        project.content.opening_hours = raw.get("opening_hours") or {}

        # extracted_info'ya da ekle — ContentAgent bu dict'i prompt'a dahil eder
        project.extracted_info = {
            "salon_name": raw.get("salon_name", ""),
            "address": raw.get("address", ""),
            "phone": raw.get("phone", ""),
            "cuisine_type": raw.get("cuisine_type", ""),
            "description": raw.get("description", ""),
            "opening_hours": raw.get("opening_hours", {}),
            "website_type": project.website_type,
            "domain_type": raw.get("domain_type", "subdomain"),
            "desired_domain": raw.get("desired_domain", ""),
        }

        # Domain tercihini portal seçimine göre ayarla
        domain_type = raw.get("domain_type", "subdomain")
        if domain_type in ("own", "new"):
            project.domain_preference = "own_domain"
            project.desired_domain = raw.get("desired_domain", "")
        else:
            project.domain_preference = "subdomain"

        # Website tipine göre varsayılan template seç
        type_default = {
            "basic": "basic_01",
            "reservation": "reservation_01",
            "ordering": "ordering_01",
        }
        project.template_id = type_default.get(project.website_type, "basic_01")
        project.status = "in_progress"
        project.current_step = "content_generation"
        await self.db.save_project(project)

        logger.info(f"Portal pipeline başladı: {project_id} / {project.website_type} / template: {project.template_id}")

        # Admin bildirimi
        await self.notifier.notify_admin(
            f"🚀 Portal pipeline başladı!\n"
            f"Proje: {project_id}\n"
            f"Salon: {project.content.salon_name}\n"
            f"Tip: {project.website_type}"
        )

        # Agent 3: Content (InputAgent ve ImageAgent atlandı)
        project = await self._run_step(project, "ContentAgent", self.content_agent.process)
        if project.status == "failed":
            return project

        # Agent 4: Assembly
        project = await self._run_step(project, "AssemblyAgent", self.assembly_agent.process)
        if project.status == "failed":
            return project

        # Agent 5: Domain
        async def _check_domain(p):
            return await self.domain_agent.process(p, self.db)

        project = await self._run_step(project, "DomainAgent", _check_domain)
        if project.status == "failed":
            return project

        if project.status == "waiting_user":
            # Subdomain çakışması — admin paneli üzerinden çözülecek
            await self.notifier.notify_admin(
                f"⚠️ Domain çakışması!\nProje: {project_id}\nÖnerilen: {project.desired_domain}"
            )
            await self.db.save_project(project)
            return project

        # Agent 6: Deploy
        async def _deploy(p):
            return await self.deploy_agent.process(p, self.supabase_url, self.supabase_anon_key)

        project = await self._run_step(project, "DeployAgent", _deploy)
        if project.status == "failed":
            return project

        # Tamamlandı
        await self.db.save_project(project)
        await self._update_portal_fields(project)

        # Müşteriye Telegram bildirimi (bağlıysa)
        if project.telegram_user_id:
            admin_key = project.extracted_info.get("admin_panel_key", "")
            admin_info = ""
            if admin_key:
                admin_info = (
                    f"📊 Admin panel: {project.live_url}/admin\n"
                    f"🔑 Panel şifresi: `{admin_key}`\n\n"
                )
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"🎉 *Siteniz yayında!*\n\n🔗 {project.live_url}\n\n{admin_info}"
            )

        await self.notifier.notify_admin(
            f"✅ Portal pipeline tamamlandı!\n"
            f"Proje: {project_id}\n"
            f"Site: {project.live_url}"
        )
        await self.notifier.send_completion_email(project)
        logger.info(f"Portal pipeline tamamlandı: {project.live_url}")
        return project

    async def resume_after_subdomain_conflict(
        self, project_id: str, user_input: str
    ) -> Optional[RestaurantProject]:
        """Subdomain çakışması sonrası kullanıcının cevabını işler ve pipeline'a devam eder."""
        project = await self.db.get_project(project_id)
        if not project or project.status != "waiting_user" or project.current_step != "subdomain_conflict":
            return None

        project = await self.domain_agent.process_subdomain_response(project, user_input, self.db)

        if project.status == "waiting_user":
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"⚠️ Bu isim de uygun değil.\n\n"
                f"🆕 Önerilen adres: `{project.desired_domain}`\n\n"
                f"Kabul etmek için *evet* yazın, ya da farklı bir isim önerin."
            )
            await self.db.save_project(project)
            return project

        await self.notifier.notify_telegram(
            project.telegram_user_id,
            f"🌐 Web siteniz şu adreste yayınlanacak: `{project.purchased_domain}`\n"
            f"Yayına alınıyor..."
        )

        # Deploy
        async def _deploy(p):
            return await self.deploy_agent.process(p, self.supabase_url, self.supabase_anon_key)

        project = await self._run_step(project, "DeployAgent", _deploy)

        if project.status != "failed":
            await self._update_portal_fields(project)
            await self.notifier.notify_telegram(
                project.telegram_user_id,
                f"🎉 *Site yayında!*\n\n🔗 {project.live_url}"
            )
            await self.notifier.send_completion_email(project)
            await self._request_contact_info(project)
            return project

        await self.db.save_project(project)
        return project
