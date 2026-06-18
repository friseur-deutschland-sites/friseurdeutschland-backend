from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal, Optional
from datetime import datetime, timezone
import uuid


class ProcessedImage(BaseModel):
    original_path: str
    processed_path: str
    category: Literal["hero", "interior", "exterior", "logo", "staff", "gallery"]
    width: int
    height: int
    description: str = ""


class GeneratedContent(BaseModel):
    salon_name: str = ""
    tagline: str = ""
    about_text: str = ""
    opening_hours: dict = Field(default_factory=dict)
    address: str = ""
    phone: str = ""
    email: str = ""
    seo_title: str = ""
    seo_description: str = ""
    impressum: str = ""
    datenschutz: str = ""
    language: str = "de"


class DomainOption(BaseModel):
    name: str
    available: bool
    price_usd: float = 0.0


class SalonProject(BaseModel):
    model_config = ConfigDict(extra="ignore")

    project_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    # Müşteri bilgileri
    telegram_user_id: str
    telegram_username: str = ""
    salon_name: str = ""
    template_id: str = ""
    domain_preference: Literal["own_domain", "subdomain"] = "subdomain"

    # İletişim bilgileri
    contact_name: str = ""
    contact_phone: str = ""
    contact_email: str = ""
    contact_consent_at: Optional[datetime] = None

    # Partner sistemi
    partner_telegram_id: str = ""

    # Ham girdi
    raw_photo_paths: list[str] = Field(default_factory=list)
    raw_description: str = ""
    input_language: Literal["tr", "de", "en"] = "de"

    # Agent 1 (Input) çıktısı
    transcribed_text: str = ""
    extracted_info: dict = Field(default_factory=dict)

    # Agent 2 (Image) çıktısı
    processed_images: list[ProcessedImage] = Field(default_factory=list)
    image_analysis: dict = Field(default_factory=dict)

    # Agent 3 (Content) çıktısı
    content: GeneratedContent = Field(default_factory=GeneratedContent)

    # Agent 4 (Assembly) çıktısı
    build_path: str = ""
    github_repo_url: str = ""

    # Agent 5 (Domain) çıktısı
    desired_domain: str = ""
    domain_alternatives: list[DomainOption] = Field(default_factory=list)
    purchased_domain: str = ""

    # Agent 6 (Deploy) çıktısı
    vercel_project_id: str = ""
    deployment_url: str = ""
    live_url: str = ""

    # State machine
    current_step: str = "waiting_input"
    status: Literal["pending", "in_progress", "waiting_user", "completed", "failed"] = "pending"
    errors: list[str] = Field(default_factory=list)
    retry_count: int = 0

    @field_validator("input_language", mode="before")
    @classmethod
    def _safe_language(cls, v):
        return v if v in ("tr", "de", "en") else "de"

    @field_validator("domain_preference", mode="before")
    @classmethod
    def _safe_domain_preference(cls, v):
        return v if v in ("own_domain", "subdomain") else "subdomain"

    def mark_step(self, step: str) -> None:
        self.current_step = step
        self.updated_at = datetime.now(timezone.utc)

    def fail(self, error: str) -> None:
        self.errors.append(error)
        self.status = "failed"
        self.updated_at = datetime.now(timezone.utc)

    def complete(self) -> None:
        self.status = "completed"
        self.current_step = "done"
        self.updated_at = datetime.now(timezone.utc)


# Geriye dönük uyumluluk için takma ad
RestaurantProject = SalonProject
