"""Bot kullanıcıları için parola hash'leme (PBKDF2-SHA256)."""

import hashlib
import hmac
import os

ITERATIONS = 200_000


def hash_password(password: str) -> str:
    """Parolayı rastgele salt ile hash'ler. Format: '<salt_hex>$<hash_hex>'."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Parolayı kayıtlı hash ile sabit zamanlı karşılaştırır."""
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        digest = hashlib.pbkdf2_hmac(
            "sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), ITERATIONS
        )
        return hmac.compare_digest(digest.hex(), digest_hex)
    except Exception:
        return False


def phones_match(phone_a: str, phone_b: str) -> bool:
    """İki telefon numarasını format farklarını yok sayarak karşılaştırır
    (son 10 hane). Kayıtlı numara boşsa eşleşme aranmaz (True)."""
    digits_a = "".join(c for c in phone_a if c.isdigit())
    digits_b = "".join(c for c in phone_b if c.isdigit())
    if not digits_b:
        return True
    return digits_a[-10:] == digits_b[-10:]
