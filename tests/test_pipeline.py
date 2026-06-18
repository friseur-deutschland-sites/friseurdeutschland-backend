"""
Pipeline testleri — her agent bağımsız test edilebilir.
pytest tests/ komutu ile çalıştır.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from models.state import RestaurantProject, GeneratedContent


def make_project(**kwargs) -> RestaurantProject:
    return RestaurantProject(
        telegram_user_id="12345",
        telegram_username="testuser",
        **kwargs
    )


# ─── Input Agent ────────────────────────────────────────────────────────────

class TestInputAgent:
    @pytest.mark.asyncio
    async def test_extract_info_from_text(self):
        from agents.input_agent import InputAgent
        agent = InputAgent(openai_api_key="test")

        mock_response = MagicMock()
        mock_response.choices[0].message.content = '{"restaurant_name":"Test","website_type":"basic","language":"de","address":"","phone":"","email":"","opening_hours":{},"cuisine_type":"Italian","price_range":"mid","special_features":[],"additional_notes":""}'

        with patch.object(agent.client.chat.completions, "create", new=AsyncMock(return_value=mock_response)):
            result = await agent.extract_info("Test Restaurant, Berlin")

        assert result["restaurant_name"] == "Test"
        assert result["website_type"] == "basic"

    @pytest.mark.asyncio
    async def test_select_template_basic(self):
        from agents.input_agent import InputAgent
        agent = InputAgent(openai_api_key="test")

        mock_response = MagicMock()
        mock_response.choices[0].message.content = "basic_02"

        with patch.object(agent.client.chat.completions, "create", new=AsyncMock(return_value=mock_response)):
            template = await agent.select_template({"website_type": "basic", "price_range": "mid"})

        assert template == "basic_02"

    @pytest.mark.asyncio
    async def test_invalid_template_falls_back(self):
        from agents.input_agent import InputAgent
        agent = InputAgent(openai_api_key="test")

        mock_response = MagicMock()
        mock_response.choices[0].message.content = "invalid_template"

        with patch.object(agent.client.chat.completions, "create", new=AsyncMock(return_value=mock_response)):
            template = await agent.select_template({})

        assert template == "basic_01"


# ─── Content Agent ─────────────────────────────────────────────────────────

class TestContentAgent:
    def test_impressum_generation(self):
        from agents.content_agent import ContentAgent
        agent = ContentAgent(openai_api_key="test")
        info = {
            "restaurant_name": "Bella Italia",
            "address": "Hauptstr. 1, 10115 Berlin",
            "phone": "+49 30 1234567",
            "email": "info@bella.de"
        }
        impressum = agent._build_impressum(info)
        assert "Bella Italia" in impressum
        assert "§ 5 TMG" in impressum

    def test_datenschutz_contains_gdpr_sections(self):
        from agents.content_agent import ContentAgent
        agent = ContentAgent(openai_api_key="test")
        info = {"restaurant_name": "Test", "address": "Berlin", "email": "test@test.de"}
        ds = agent._build_datenschutz(info)
        assert "DSGVO" in ds or "Datenschutz" in ds
        assert "test@test.de" in ds


# ─── Domain Agent ──────────────────────────────────────────────────────────

class TestDomainAgent:
    def test_domain_candidates_generation(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api")
        candidates = agent._generate_domain_candidates("Bella Italia Berlin")
        assert any(".de" in c for c in candidates)
        assert len(candidates) >= 3

    def test_domain_name_sanitization(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api")
        candidates = agent._generate_domain_candidates("Café & Bistro München!")
        for c in candidates:
            domain_part = c.rsplit(".", 1)[0]
            assert all(ch.isalnum() or ch == "-" for ch in domain_part)

    def test_subdomain_generation(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")
        subdomain = agent._generate_subdomain("Pizza Roma Berlin")
        assert subdomain == "pizza-roma-berlin.gastroseiten.de"

    def test_subdomain_handles_german_umlauts(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")
        subdomain = agent._generate_subdomain("Café & Bistro!! München")
        assert subdomain == "cafe-bistro-muenchen.gastroseiten.de"

    @pytest.mark.asyncio
    async def test_process_assigns_subdomain_without_namecheap_call(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        with patch.object(agent, "check_availability", new=AsyncMock()) as mock_check:
            project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
            project = await agent.process(project)

        mock_check.assert_not_called()
        assert project.purchased_domain == "pizza-roma.gastroseiten.de"
        assert project.status != "failed"

    @pytest.mark.asyncio
    async def test_process_subdomain_without_base_domain_fails(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="")

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project = await agent.process(project)

        assert project.status == "failed"

    @pytest.mark.asyncio
    async def test_process_subdomain_no_collision_keeps_base_slug(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        db = AsyncMock()
        db.is_domain_taken = AsyncMock(return_value=False)

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project = await agent.process(project, db)

        assert project.purchased_domain == "pizza-roma.gastroseiten.de"
        db.is_domain_taken.assert_called_once_with(
            "pizza-roma.gastroseiten.de", exclude_project_id=project.project_id
        )

    @pytest.mark.asyncio
    async def test_process_subdomain_collision_asks_user(self):
        """Çakışma varsa otomatik alternatif ATANMAZ — kullanıcıya sorulur."""
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        db = AsyncMock()
        db.is_domain_taken = AsyncMock(return_value=True)

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project = await agent.process(project, db)

        assert project.purchased_domain == ""
        assert project.status == "waiting_user"
        assert project.current_step == "subdomain_conflict"
        assert project.desired_domain == "pizza-roma-2.gastroseiten.de"
        db.is_domain_taken.assert_called_once_with(
            "pizza-roma.gastroseiten.de", exclude_project_id=project.project_id
        )

    @pytest.mark.asyncio
    async def test_subdomain_response_accepts_suggestion(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        db = AsyncMock()
        db.is_domain_taken = AsyncMock(return_value=False)

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project.status = "waiting_user"
        project.current_step = "subdomain_conflict"
        project.desired_domain = "pizza-roma-2.gastroseiten.de"

        project = await agent.process_subdomain_response(project, "evet", db)

        assert project.purchased_domain == "pizza-roma-2.gastroseiten.de"
        assert project.status != "waiting_user"
        assert project.current_step == "domain_done"
        assert project.desired_domain == ""

    @pytest.mark.asyncio
    async def test_subdomain_response_with_new_name_available(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        db = AsyncMock()
        db.is_domain_taken = AsyncMock(return_value=False)

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project.status = "waiting_user"
        project.current_step = "subdomain_conflict"
        project.desired_domain = "pizza-roma-2.gastroseiten.de"

        project = await agent.process_subdomain_response(project, "Pizza Roma Kreuzberg", db)

        assert project.purchased_domain == "pizza-roma-kreuzberg.gastroseiten.de"
        assert project.status != "waiting_user"

    @pytest.mark.asyncio
    async def test_own_domain_fails_fast_when_public_ip_changed(self):
        """Genel IP, whitelist'teki IP'den farklıysa Namecheap'e hiç gitmeden açıklayıcı hata verir."""
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api")

        with patch.object(agent, "_get_public_ip", new=AsyncMock(return_value="5.6.7.8")), \
             patch.object(agent, "purchase_domain", new=AsyncMock()) as mock_purchase:
            project = make_project(
                restaurant_name="Pizza Roma",
                domain_preference="own_domain",
            )
            project.purchased_domain = "pizzaroma.de"
            project = await agent.process(project)

        mock_purchase.assert_not_called()
        assert project.status == "failed"
        assert "5.6.7.8" in project.errors[-1]

    @pytest.mark.asyncio
    async def test_own_domain_proceeds_when_ip_matches(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api")

        with patch.object(agent, "_get_public_ip", new=AsyncMock(return_value="1.2.3.4")), \
             patch.object(agent, "purchase_domain", new=AsyncMock(return_value=True)), \
             patch.object(agent, "set_nameservers", new=AsyncMock(return_value=True)):
            project = make_project(
                restaurant_name="Pizza Roma",
                domain_preference="own_domain",
            )
            project.purchased_domain = "pizzaroma.de"
            project = await agent.process(project)

        assert project.status != "failed"
        assert project.current_step == "domain_done"

    @pytest.mark.asyncio
    async def test_subdomain_response_new_name_also_taken_asks_again(self):
        from agents.domain_agent import DomainAgent
        agent = DomainAgent("u", "k", "1.2.3.4", "https://test.api", base_domain="gastroseiten.de")

        db = AsyncMock()
        db.is_domain_taken = AsyncMock(return_value=True)

        project = make_project(restaurant_name="Pizza Roma", domain_preference="subdomain")
        project.status = "waiting_user"
        project.current_step = "subdomain_conflict"
        project.desired_domain = "pizza-roma-2.gastroseiten.de"

        project = await agent.process_subdomain_response(project, "Pizza Roma Kreuzberg", db)

        assert project.status == "waiting_user"
        assert project.current_step == "subdomain_conflict"
        assert project.desired_domain == "pizza-roma-kreuzberg-2.gastroseiten.de"


# ─── Model Dayanıklılığı ───────────────────────────────────────────────────

class TestModelResilience:
    def test_invalid_literals_fall_back_to_defaults(self):
        project = RestaurantProject(
            telegram_user_id="1",
            input_language="",       # LLM boş döndürmüş olabilir
            website_type="bilinmeyen",
            domain_preference=None,
        )
        assert project.input_language == "de"
        assert project.website_type == "basic"
        assert project.domain_preference == "subdomain"


# ─── Açılış Saatleri Normalizasyonu ────────────────────────────────────────

class TestOpeningHoursNormalization:
    def test_english_days_become_german(self):
        from agents.content_agent import normalize_opening_hours
        hours = {"monday": "kapalı", "tuesday": "11:30-22:00", "sunday": "12:00-21:00"}
        result = normalize_opening_hours(hours)
        assert result == {
            "Montag": "Ruhetag",
            "Dienstag": "11:30-22:00",
            "Sonntag": "12:00-21:00",
        }

    def test_turkish_days_become_german(self):
        from agents.content_agent import normalize_opening_hours
        hours = {"pazartesi": "kapalı", "cuma": "10:00-23:00"}
        result = normalize_opening_hours(hours)
        assert result == {"Montag": "Ruhetag", "Freitag": "10:00-23:00"}

    def test_days_are_ordered_monday_first(self):
        from agents.content_agent import normalize_opening_hours
        hours = {"sunday": "12-21", "wednesday": "11-22", "monday": "11-22"}
        assert list(normalize_opening_hours(hours).keys()) == ["Montag", "Mittwoch", "Sonntag"]

    def test_closed_variants(self):
        from agents.content_agent import normalize_opening_hours
        for word in ["closed", "geschlossen", "Kapalı", "Ruhetag"]:
            assert normalize_opening_hours({"monday": word})["Montag"] == "Ruhetag"


# ─── Kimlik Doğrulama ──────────────────────────────────────────────────────

class TestAuth:
    def test_hash_and_verify(self):
        from utils.auth import hash_password, verify_password
        stored = hash_password("Gizli123!")
        assert verify_password("Gizli123!", stored)
        assert not verify_password("yanlis", stored)

    def test_same_password_different_hashes(self):
        from utils.auth import hash_password
        assert hash_password("abc") != hash_password("abc")  # rastgele salt

    def test_verify_garbage_stored_value(self):
        from utils.auth import verify_password
        assert not verify_password("abc", "bozuk-deger")

    def test_phones_match_ignores_formatting(self):
        from utils.auth import phones_match
        assert phones_match("+49 170 1234567", "01701234567")
        assert phones_match("491701234567", "+49 170 123 45 67")
        assert not phones_match("+49 170 1234567", "+49 170 9999999")
        assert phones_match("+49 170 1234567", "")  # kayıtlı numara yoksa kontrol atlanır


# ─── Assembly Agent ────────────────────────────────────────────────────────

class TestAssemblyAgent:
    def test_missing_template_falls_back_to_basic_01(self, tmp_path):
        from agents.assembly_agent import AssemblyAgent
        (tmp_path / "basic_01").mkdir()

        agent = AssemblyAgent("token", "org", str(tmp_path), str(tmp_path / "builds"))
        resolved = agent._resolve_template("basic_03")

        assert resolved.name == "basic_01"

    def test_existing_template_used_directly(self, tmp_path):
        from agents.assembly_agent import AssemblyAgent
        (tmp_path / "basic_01").mkdir()
        (tmp_path / "reservation_02").mkdir()

        agent = AssemblyAgent("token", "org", str(tmp_path), str(tmp_path / "builds"))
        resolved = agent._resolve_template("reservation_02")

        assert resolved.name == "reservation_02"

    def test_no_templates_at_all_raises(self, tmp_path):
        from agents.assembly_agent import AssemblyAgent
        agent = AssemblyAgent("token", "org", str(tmp_path), str(tmp_path / "builds"))

        with pytest.raises(FileNotFoundError):
            agent._resolve_template("basic_01")


# ─── İletişim Bilgisi Ayrıştırma ───────────────────────────────────────────

class TestContactParsing:
    def test_parse_full_contact(self):
        from telegram_bot.bot import parse_contact_text
        info = parse_contact_text("Ahmet Yılmaz, +49 170 1234567, ahmet@mail.de")
        assert info["email"] == "ahmet@mail.de"
        assert info["phone"].startswith("+49")
        assert "Ahmet" in info["name"]

    def test_parse_email_only(self):
        from telegram_bot.bot import parse_contact_text
        info = parse_contact_text("info@pizzaroma.de")
        assert info["email"] == "info@pizzaroma.de"
        assert info["phone"] == ""

    def test_parse_phone_only(self):
        from telegram_bot.bot import parse_contact_text
        info = parse_contact_text("0170 123 45 67")
        assert info["phone"] != ""
        assert info["email"] == ""

    def test_parse_no_contact_info(self):
        from telegram_bot.bot import parse_contact_text
        info = parse_contact_text("merhaba nasılsınız")
        assert info["phone"] == ""
        assert info["email"] == ""


# ─── Orchestrator ──────────────────────────────────────────────────────────

class TestOrchestrator:
    @pytest.mark.asyncio
    async def test_failed_step_retries(self):
        from agents.orchestrator import Orchestrator

        call_count = 0

        async def failing_agent(project):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                project.fail("Geçici hata")
            else:
                project.mark_step("done")
                project.status = "in_progress"
            return project

        orch = Orchestrator(
            input_agent=None, image_agent=None, content_agent=None,
            assembly_agent=None, domain_agent=None, deploy_agent=None,
            db=AsyncMock(), notifier=AsyncMock(),
            supabase_url="", supabase_anon_key=""
        )

        project = make_project()
        project = await orch._run_step(project, "TestStep", failing_agent)

        assert call_count == 3
        assert project.status != "failed"

    @pytest.mark.asyncio
    async def test_permanently_failed_step(self):
        from agents.orchestrator import Orchestrator

        async def always_fails(project):
            project.fail("Kalıcı hata")
            return project

        orch = Orchestrator(
            input_agent=None, image_agent=None, content_agent=None,
            assembly_agent=None, domain_agent=None, deploy_agent=None,
            db=AsyncMock(), notifier=AsyncMock(notify_admin=AsyncMock()),
            supabase_url="", supabase_anon_key=""
        )

        project = make_project()
        project = await orch._run_step(project, "TestStep", always_fails)

        assert project.status == "failed"
