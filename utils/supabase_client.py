"""Supabase ile proje durumu okuma/yazma."""

import json
import logging
from typing import Optional

from supabase import create_client, Client
from models.state import SalonProject

logger = logging.getLogger(__name__)


class SupabaseClient:
    def __init__(self, url: str, service_role_key: str):
        self.client: Client = create_client(url, service_role_key)

    async def save_project(self, project: SalonProject) -> None:
        data = json.loads(project.model_dump_json())
        self.client.table("salon_projects").upsert(data).execute()

    async def get_project(self, project_id: str) -> Optional[SalonProject]:
        result = self.client.table("salon_projects").select("*").eq("project_id", project_id).single().execute()
        if result.data:
            return SalonProject(**result.data)
        return None

    async def get_projects_by_user(self, telegram_user_id: str) -> list[SalonProject]:
        result = (
            self.client.table("salon_projects")
            .select("*")
            .eq("telegram_user_id", telegram_user_id)
            .order("created_at", desc=True)
            .execute()
        )
        return [SalonProject(**row) for row in result.data]

    async def update_step(self, project_id: str, step: str, status: str) -> None:
        self.client.table("salon_projects").update({
            "current_step": step, "status": status
        }).eq("project_id", project_id).execute()

    async def is_domain_taken(self, domain: str, exclude_project_id: str = "") -> bool:
        """Bu domain/subdomain daha önce başka bir projeye atanmış mı kontrol eder."""
        result = (
            self.client.table("salon_projects")
            .select("project_id")
            .eq("purchased_domain", domain)
            .execute()
        )
        rows = result.data or []
        return any(row.get("project_id") != exclude_project_id for row in rows)

    # ── Bot kullanıcıları (giriş kontrolü) ─────────────────────────────────

    async def get_bot_user(self, username: str) -> Optional[dict]:
        result = (
            self.client.table("bot_users")
            .select("*")
            .eq("username", username)
            .eq("is_active", True)
            .execute()
        )
        return result.data[0] if result.data else None

    async def get_portal_user_by_telegram(self, telegram_user_id: str) -> Optional[dict]:
        """Portal kullanıcısını Telegram ID'siyle arar (can_use_telegram kontrolü dahil)."""
        if not telegram_user_id:
            return None
        result = (
            self.client.table("portal_users")
            .select("id,email,can_use_telegram,telegram_user_id")
            .eq("telegram_user_id", telegram_user_id)
            .eq("is_active", True)
            .eq("can_use_telegram", True)
            .execute()
        )
        return result.data[0] if result.data else None

    async def get_bot_user_by_telegram(self, telegram_user_id: str) -> Optional[dict]:
        if not telegram_user_id:
            return None
        result = (
            self.client.table("bot_users")
            .select("*")
            .eq("telegram_user_id", telegram_user_id)
            .eq("is_active", True)
            .execute()
        )
        return result.data[0] if result.data else None

    async def upsert_bot_user(self, username: str, password_hash: str, phone: str = "") -> None:
        self.client.table("bot_users").upsert({
            "username": username,
            "password_hash": password_hash,
            "phone": phone,
            "is_active": True,
        }).execute()

    async def bind_bot_user_telegram(self, username: str, telegram_user_id: str) -> None:
        self.client.table("bot_users").update(
            {"telegram_user_id": telegram_user_id}
        ).eq("username", username).execute()

    async def update_bot_user_phone(self, username: str, phone: str) -> None:
        self.client.table("bot_users").update({"phone": phone}).eq("username", username).execute()

    async def list_bot_users(self) -> list[dict]:
        result = self.client.table("bot_users").select(
            "username, phone, telegram_user_id, is_active, created_at"
        ).order("created_at").execute()
        return result.data or []

    # ── Partner (bayilik) sistemi ──────────────────────────────────────────

    async def get_partner(self, telegram_user_id: str) -> Optional[dict]:
        """Aktif partner kaydını döner, yoksa None."""
        result = (
            self.client.table("partners")
            .select("*")
            .eq("telegram_user_id", telegram_user_id)
            .eq("is_active", True)
            .execute()
        )
        return result.data[0] if result.data else None

    async def add_partner(self, telegram_user_id: str, name: str, commission_rate: float = 20.0) -> None:
        self.client.table("partners").upsert({
            "telegram_user_id": telegram_user_id,
            "name": name,
            "commission_rate": commission_rate,
            "is_active": True,
        }).execute()

    async def list_partners(self) -> list[dict]:
        result = self.client.table("partners").select("*").order("created_at").execute()
        return result.data or []

    async def update_portal_fields(
        self,
        project_id: str,
        city: str = "",
        logo_url: str = "",
        cover_photo_url: str = "",
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> None:
        """Portalda görünmesi için salon_projects üzerindeki hızlı erişim alanlarını günceller."""
        payload: dict = {}
        if city:
            payload["city"] = city
        if logo_url:
            payload["logo_url"] = logo_url
        if cover_photo_url:
            payload["cover_photo_url"] = cover_photo_url
        if latitude is not None:
            payload["latitude"] = latitude
        if longitude is not None:
            payload["longitude"] = longitude
        if payload:
            self.client.table("salon_projects").update(payload).eq("project_id", project_id).execute()

    async def count_completed_projects_by_partner(self, partner_telegram_id: str) -> int:
        result = (
            self.client.table("salon_projects")
            .select("project_id", count="exact")
            .eq("partner_telegram_id", partner_telegram_id)
            .eq("status", "completed")
            .execute()
        )
        return result.count or 0
