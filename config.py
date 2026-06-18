from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str
    anthropic_api_key: str

    # Telegram
    telegram_bot_token: str
    telegram_admin_chat_id: str

    # Supabase
    supabase_url: str
    supabase_service_role_key: str
    supabase_publishable_key: str = ""

    # Namecheap
    namecheap_api_user: str
    namecheap_api_key: str
    namecheap_client_ip: str
    namecheap_sandbox: bool = True

    # Subdomain altyapısı (ücretsiz siteler için)
    base_domain: str = ""

    # Vercel
    vercel_token: str
    vercel_team_id: str = ""

    # GitHub
    github_token: str
    github_org: str

    # Resend
    resend_api_key: str
    resend_from_email: str

    # Twilio (SMS doğrulama — opsiyonel, boşsa e-posta kullanılır)
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_from_number: str = ""

    # App
    app_env: str = "development"
    templates_dir: Path = Path("./templates")
    builds_dir: Path = Path("./builds")
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def namecheap_api_url(self) -> str:
        if self.namecheap_sandbox:
            return "https://api.sandbox.namecheap.com/xml.response"
        return "https://api.namecheap.com/xml.response"


settings = Settings()
