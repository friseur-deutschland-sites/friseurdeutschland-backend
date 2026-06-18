"""
Kurulum Doğrulama — .env içindeki tüm API anahtarlarını gerçekten test eder.

Kullanım:
    venv\\Scripts\\activate
    python check_setup.py

Her servis için ✅ / ❌ gösterir ve hatanın nedenini açıklar.
"""

import os
import sys

import httpx
from dotenv import load_dotenv

# Windows konsolunda emoji/Unicode desteği
if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

load_dotenv()

OK = "✅"
FAIL = "❌"
SKIP = "⚪"

# .env.example'daki placeholder değerler — doldurulmamış demektir
PLACEHOLDERS = {
    "sk-...", "sk-ant-...", "123456:ABC-...", "123456789",
    "https://xxxx.supabase.co", "eyJ...", "username", "xxxxx",
    "1.2.3.4", "team_xxxx", "ghp_xxxx", "re_xxxx",
    "noreply@yourdomain.com", "sb_secret_...", "sb_publishable_...",
}

results: list[tuple[str, str, str]] = []


def record(name: str, ok: bool, detail: str = "") -> None:
    results.append((OK if ok else FAIL, name, detail))


def get_env(key: str) -> str:
    value = (os.getenv(key) or "").strip()
    return "" if value in PLACEHOLDERS else value


def check_telegram() -> None:
    token = get_env("TELEGRAM_BOT_TOKEN")
    if not token:
        record("Telegram Bot", False, "TELEGRAM_BOT_TOKEN doldurulmamış")
        return
    try:
        r = httpx.get(f"https://api.telegram.org/bot{token}/getMe", timeout=15)
        data = r.json()
        if data.get("ok"):
            record("Telegram Bot", True, f"@{data['result']['username']}")
        else:
            record("Telegram Bot", False, f"Token geçersiz: {data.get('description', '')}")
    except Exception as e:
        record("Telegram Bot", False, str(e))

    if not get_env("TELEGRAM_ADMIN_CHAT_ID"):
        record("Telegram Admin ID", False, "TELEGRAM_ADMIN_CHAT_ID doldurulmamış (@userinfobot'tan al)")
    else:
        record("Telegram Admin ID", True, "")


def check_openai() -> None:
    key = get_env("OPENAI_API_KEY")
    if not key:
        record("OpenAI", False, "OPENAI_API_KEY doldurulmamış")
        return
    try:
        r = httpx.get(
            "https://api.openai.com/v1/models",
            headers={"Authorization": f"Bearer {key}"}, timeout=15
        )
        if r.status_code == 200:
            record("OpenAI", True, "API anahtarı geçerli")
        elif r.status_code == 401:
            record("OpenAI", False, "API anahtarı geçersiz (401)")
        else:
            record("OpenAI", False, f"HTTP {r.status_code}")
    except Exception as e:
        record("OpenAI", False, str(e))


def check_supabase() -> None:
    url = get_env("SUPABASE_URL")
    key = get_env("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        record("Supabase", False, "SUPABASE_URL veya SUPABASE_SERVICE_ROLE_KEY doldurulmamış")
        return
    try:
        r = httpx.get(
            f"{url}/rest/v1/salon_projects?select=project_id&limit=1",
            headers={"apikey": key, "Authorization": f"Bearer {key}"}, timeout=15
        )
        if r.status_code == 200:
            record("Supabase", True, "Bağlantı + salon_projects tablosu OK")
        elif r.status_code in (404, 406):
            record("Supabase", False,
                   "Bağlantı OK ama tablo yok — SQL Editor'da config/supabase_schema.sql'i çalıştır")
        else:
            record("Supabase", False, f"HTTP {r.status_code}: {r.text[:100]}")
    except Exception as e:
        record("Supabase", False, str(e))

    # partners tablosu da var mı? (şema güncel mi)
    try:
        r = httpx.get(
            f"{url}/rest/v1/partners?select=telegram_user_id&limit=1",
            headers={"apikey": key, "Authorization": f"Bearer {key}"}, timeout=15
        )
        if r.status_code == 200:
            record("Supabase (partners)", True, "Şema güncel")
        else:
            record("Supabase (partners)", False,
                   "partners tablosu yok — supabase_schema.sql'in GÜNCEL halini tekrar çalıştır")
    except Exception as e:
        record("Supabase (partners)", False, str(e))

    # Publishable key (web sitelerine gömülecek public anahtar)
    if get_env("SUPABASE_PUBLISHABLE_KEY"):
        record("Supabase (publishable)", True, "Web siteleri için public anahtar girilmiş")
    else:
        record("Supabase (publishable)", False,
               "SUPABASE_PUBLISHABLE_KEY doldurulmamış (API Keys → Publishable key, sb_publishable_...)")


def check_vercel() -> None:
    token = get_env("VERCEL_TOKEN")
    if not token:
        record("Vercel", False, "VERCEL_TOKEN doldurulmamış")
        return
    try:
        r = httpx.get(
            "https://api.vercel.com/v2/user",
            headers={"Authorization": f"Bearer {token}"}, timeout=15
        )
        if r.status_code == 200:
            user = r.json().get("user", {})
            record("Vercel", True, f"Hesap: {user.get('username') or user.get('email', '')}")
        else:
            record("Vercel", False, f"Token geçersiz (HTTP {r.status_code})")
    except Exception as e:
        record("Vercel", False, str(e))


def check_github() -> None:
    token = get_env("GITHUB_TOKEN")
    org = get_env("GITHUB_ORG")
    if not token:
        record("GitHub", False, "GITHUB_TOKEN doldurulmamış")
        return
    try:
        headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
        r = httpx.get("https://api.github.com/user", headers=headers, timeout=15)
        if r.status_code != 200:
            record("GitHub", False, f"Token geçersiz (HTTP {r.status_code})")
            return
        record("GitHub", True, f"Hesap: {r.json().get('login', '')}")

        if org:
            r2 = httpx.get(f"https://api.github.com/orgs/{org}", headers=headers, timeout=15)
            if r2.status_code == 200:
                record("GitHub Org", True, f"{org} erişilebilir")
            else:
                record("GitHub Org", False,
                       f"'{org}' organizasyonuna erişilemiyor — token'da admin:org/write:org yetkisi var mı?")
        else:
            record("GitHub Org", False, "GITHUB_ORG doldurulmamış")
    except Exception as e:
        record("GitHub", False, str(e))


def check_resend() -> None:
    key = get_env("RESEND_API_KEY")
    if not key:
        record("Resend", False, "RESEND_API_KEY doldurulmamış")
        return
    try:
        r = httpx.get(
            "https://api.resend.com/domains",
            headers={"Authorization": f"Bearer {key}"}, timeout=15
        )
        if r.status_code == 200:
            record("Resend", True, "API anahtarı geçerli")
        else:
            record("Resend", False, f"Anahtar geçersiz (HTTP {r.status_code})")
    except Exception as e:
        record("Resend", False, str(e))


def check_namecheap() -> None:
    user = get_env("NAMECHEAP_API_USER")
    key = get_env("NAMECHEAP_API_KEY")
    ip = get_env("NAMECHEAP_CLIENT_IP")
    sandbox = (os.getenv("NAMECHEAP_SANDBOX", "true").lower() == "true")
    api_url = ("https://api.sandbox.namecheap.com/xml.response"
               if sandbox else "https://api.namecheap.com/xml.response")

    if not user or not key or not ip:
        record("Namecheap", False, "NAMECHEAP_API_USER / API_KEY / CLIENT_IP eksik")
        return

    # Genel IP, .env'deki NAMECHEAP_CLIENT_IP ile aynı mı?
    try:
        current_ip = httpx.get("https://api.ipify.org", timeout=10).text.strip()
        if current_ip == ip:
            record("Namecheap IP", True, f"Genel IP eşleşiyor ({current_ip})")
        else:
            record("Namecheap IP", False,
                   f"IP DEĞİŞMİŞ! Şu anki IP: {current_ip}, .env'deki: {ip} — "
                   f"Namecheap whitelist'e {current_ip} ekle ve .env'i güncelle")
    except Exception:
        record("Namecheap IP", False, "Genel IP öğrenilemedi (kontrolü atla)")

    try:
        r = httpx.get(api_url, params={
            "ApiUser": user, "ApiKey": key, "UserName": user,
            "ClientIp": ip, "Command": "namecheap.domains.check",
            "DomainList": "example.com",
        }, timeout=20)
        body = r.text
        if 'Status="OK"' in body:
            mode = "sandbox" if sandbox else "PRODUCTION"
            record("Namecheap", True, f"API çalışıyor ({mode})")
        elif "API Key is invalid" in body or "Invalid" in body:
            record("Namecheap", False, "API anahtarı geçersiz veya IP whitelist'te değil")
        else:
            record("Namecheap", False, body[:150])
    except Exception as e:
        record("Namecheap", False, str(e))


def check_base_domain() -> None:
    base = get_env("BASE_DOMAIN")
    if not base:
        record("BASE_DOMAIN", False, "Doldurulmamış — friseurdeutschland.de olmalı")
        return
    record("BASE_DOMAIN", True, base)
    try:
        import socket
        # Nameserver kontrolü için basit DNS sorgusu (NS kaydı çözümleme)
        import subprocess
        out = subprocess.run(
            ["nslookup", "-type=NS", base],
            capture_output=True, text=True, timeout=15
        ).stdout.lower()
        if "vercel-dns.com" in out:
            record("Nameserver (Vercel)", True, "vercel-dns.com'a yönlendirilmiş")
        else:
            record("Nameserver (Vercel)", False,
                   "Henüz Vercel'e yönlendirilmemiş veya DNS yayılması sürüyor "
                   "(Namecheap → Custom DNS: ns1/ns2.vercel-dns.com)")
    except Exception:
        record("Nameserver (Vercel)", False, "DNS sorgusu yapılamadı (kontrolü atla)")


def check_anthropic() -> None:
    key = get_env("ANTHROPIC_API_KEY")
    if not key:
        record("Anthropic", False, "ANTHROPIC_API_KEY doldurulmamış (şimdilik opsiyonel)")
        return
    record("Anthropic", True, "Anahtar girilmiş")


def main() -> None:
    print("\n🔍 FriseurDeutschland Kurulum Kontrolü\n" + "─" * 50)

    check_telegram()
    check_openai()
    check_anthropic()
    check_supabase()
    check_vercel()
    check_github()
    check_resend()
    check_namecheap()
    check_base_domain()

    print()
    failed = 0
    for icon, name, detail in results:
        line = f"{icon} {name}"
        if detail:
            line += f" — {detail}"
        print(line)
        if icon == FAIL:
            failed += 1

    print("─" * 50)
    if failed == 0:
        print("🎉 Her şey hazır! Botu başlatabilirsin: python main.py")
    else:
        print(f"⚠️  {failed} sorun var — yukarıdaki ❌ satırlarını düzelt ve tekrar çalıştır.")
        sys.exit(1)


if __name__ == "__main__":
    main()
