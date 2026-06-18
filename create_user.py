"""
Komut satırından bot kullanıcısı ekler (parolayı hash'leyerek doğrudan veritabanına yazar).

Kullanım:
    venv\\Scripts\\python create_user.py <kullanici_adi> <parola> [telefon]

Örnek:
    venv\\Scripts\\python create_user.py mehmet Gizli123 +491701234567
"""

import asyncio
import sys

from config import settings
from utils.auth import hash_password
from utils.supabase_client import SupabaseClient


async def main() -> None:
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    username = sys.argv[1]
    password = sys.argv[2]
    phone = sys.argv[3] if len(sys.argv) > 3 else ""

    db = SupabaseClient(settings.supabase_url, settings.supabase_service_role_key)
    await db.upsert_bot_user(username, hash_password(password), phone)

    print(f"Kullanici eklendi: {username}" + (f" (tel: {phone})" if phone else ""))
    print("Bu kisi artik Telegram'da /start ile giris yapabilir.")


if __name__ == "__main__":
    asyncio.run(main())
