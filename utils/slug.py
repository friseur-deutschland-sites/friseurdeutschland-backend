"""Restoran adlarından DNS/Vercel/GitHub uyumlu slug üretimi.

Almanca özel karakterleri (ä, ö, ü, ß) harf karşılıklarına çevirir,
diğer aksanlı karakterleri (é, ç, ...) sadeleştirir.
"""

import unicodedata

GERMAN_TRANSLITERATIONS = {
    "ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss",
}


def slugify(text: str, max_length: int = 40) -> str:
    text = text.lower()
    for char, repl in GERMAN_TRANSLITERATIONS.items():
        text = text.replace(char, repl)

    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))

    clean = "".join(c if (c.isascii() and c.isalnum()) or c == "-" else "-" for c in text)
    while "--" in clean:
        clean = clean.replace("--", "-")
    return clean.strip("-")[:max_length]
