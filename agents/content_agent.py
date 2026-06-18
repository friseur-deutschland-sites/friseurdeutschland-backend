"""
Agent 3 — Content Writing
Görev: Almanca metin üret. SEO, Impressum, Datenschutz (GDPR zorunlu).
Model: GPT-4o-mini (yeterli kalite, düşük maliyet)
"""

import json
import logging
from string import Template

from openai import AsyncOpenAI
from models.state import SalonProject, GeneratedContent

logger = logging.getLogger(__name__)


CONTENT_PROMPT = """Du bist ein professioneller Texter für Friseursalon-Websites in Deutschland.

Erstelle alle Texte für die Website des folgenden Friseursalons auf DEUTSCH.
Behalte einen professionellen, einladenden Ton.

Salon-Informationen: {info}

Antworte NUR mit diesem JSON-Format:
{{
  "tagline": "Kurzer Werbeslogan (max 8 Wörter)",
  "about_text": "Über uns Text (100-150 Wörter)",
  "seo_title": "SEO-Titel (max 60 Zeichen)",
  "seo_description": "Meta-Beschreibung (max 155 Zeichen)",
  "welcome_heading": "Willkommensüberschrift (max 6 Wörter)",
  "welcome_subtext": "Einladungstext unter der Überschrift (max 25 Wörter)",
  "appointment_cta": "Call-to-action für Terminbuchung (max 5 Wörter)",
  "contact_heading": "Überschrift Kontaktbereich",
  "footer_text": "Fußzeilentext (max 20 Wörter)",
  "salon_label": "Salontyp auf DEUTSCH, kurz (z.B. 'Damenfriseur', 'Herrenfriseur', 'Unisex Salon', 'Barbershop')"
}}"""


# Gün adları her dilde gelebilir (kullanıcı Türkçe yazıyor, LLM bazen İngilizce
# döndürüyor) — site Almanca olduğu için deterministik olarak çevrilir.
GERMAN_DAYS = {
    "monday": "Montag", "tuesday": "Dienstag", "wednesday": "Mittwoch",
    "thursday": "Donnerstag", "friday": "Freitag", "saturday": "Samstag", "sunday": "Sonntag",
    "mon": "Montag", "tue": "Dienstag", "wed": "Mittwoch", "thu": "Donnerstag",
    "fri": "Freitag", "sat": "Samstag", "sun": "Sonntag",
    "pazartesi": "Montag", "salı": "Dienstag", "sali": "Dienstag",
    "çarşamba": "Mittwoch", "carsamba": "Mittwoch", "perşembe": "Donnerstag",
    "persembe": "Donnerstag", "cuma": "Freitag", "cumartesi": "Samstag", "pazar": "Sonntag",
    "montag": "Montag", "dienstag": "Dienstag", "mittwoch": "Mittwoch",
    "donnerstag": "Donnerstag", "freitag": "Freitag", "samstag": "Samstag", "sonntag": "Sonntag",
}

DAY_ORDER = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]

CLOSED_WORDS = {"kapalı", "kapali", "closed", "geschlossen", "ruhetag", "kapalı.", "-", ""}


def normalize_opening_hours(hours: dict) -> dict:
    """Gün adlarını Almancaya çevirir, 'kapalı/closed' → 'Ruhetag' yapar,
    günleri Pazartesi'den başlayarak sıralar."""
    normalized = {}
    for day, time in (hours or {}).items():
        key = GERMAN_DAYS.get(str(day).strip().lower(), str(day).strip().capitalize())
        value = str(time).strip()
        if value.lower() in CLOSED_WORDS:
            value = "Ruhetag"
        normalized[key] = value

    ordered = {d: normalized[d] for d in DAY_ORDER if d in normalized}
    extras = {k: v for k, v in normalized.items() if k not in DAY_ORDER}
    return {**ordered, **extras}


# Impressum ve Datenschutz sabit şablonlardan üretilir — token israfı yok
IMPRESSUM_TEMPLATE = Template("""## Impressum

**Angaben gemäß § 5 TMG**

$salon_name
$address
$phone
$email

**Verantwortlich für den Inhalt nach § 55 Abs. 2 RStV:**
$salon_name

**Haftungsausschluss:**
Die Inhalte dieser Website wurden mit größtmöglicher Sorgfalt erstellt. Für die Richtigkeit, Vollständigkeit und Aktualität der Inhalte können wir jedoch keine Gewähr übernehmen.

**Urheberrecht:**
Die durch die Seitenbetreiber erstellten Inhalte und Werke auf diesen Seiten unterliegen dem deutschen Urheberrecht. Die Vervielfältigung, Bearbeitung, Verbreitung und jede Art der Verwertung außerhalb der Grenzen des Urheberrechtes bedürfen der schriftlichen Zustimmung des jeweiligen Autors bzw. Erstellers.
""")

DATENSCHUTZ_TEMPLATE = Template("""## Datenschutzerklärung

**1. Datenschutz auf einen Blick**

Diese Datenschutzerklärung klärt Sie über die Art, den Umfang und Zweck der Verarbeitung von personenbezogenen Daten auf unserer Website auf.

**2. Verantwortliche Stelle**

$salon_name
$address
E-Mail: $email

**3. Erhebung und Speicherung personenbezogener Daten**

Beim Besuch unserer Website werden automatisch Informationen allgemeiner Natur erfasst (Server-Log-Dateien). Diese Daten erlauben keine Rückschlüsse auf Ihre Person.

**4. Kontaktformular**

Wenn Sie uns per Kontaktformular Anfragen zukommen lassen, werden Ihre Angaben zwecks Bearbeitung der Anfrage und für den Fall von Anschlussfragen gespeichert.

**5. Cookies**

Unsere Website verwendet Cookies. Durch die Nutzung unserer Website erklären Sie sich damit einverstanden.

**6. Ihre Rechte**

Sie haben jederzeit das Recht auf Auskunft, Berichtigung, Löschung oder Einschränkung der Verarbeitung Ihrer gespeicherten personenbezogenen Daten.

**7. Kontakt Datenschutzbeauftragter**

Bei Fragen zum Datenschutz wenden Sie sich an: $email
""")


REVISION_PROMPT = """Du bist Redakteur für eine Friseursalon-Website. Der Saloninhaber möchte Änderungen.

AKTUELLE DATEN (JSON):
{current}

ÄNDERUNGSWUNSCH des Inhabers (kann Türkisch, Deutsch oder Englisch sein):
{request}

Regeln:
- Wende NUR die gewünschten Änderungen an, alles andere bleibt unverändert.
- Alle Website-Texte sind auf DEUTSCH.
- opening_hours-Schlüssel sind deutsche Wochentage (Montag..Sonntag), geschlossene Tage = "Ruhetag".
- Gib das VOLLSTÄNDIGE aktualisierte JSON im exakt selben Format zurück."""


class ContentAgent:
    def __init__(self, openai_api_key: str):
        self.client = AsyncOpenAI(api_key=openai_api_key)

    def _build_impressum(self, info: dict) -> str:
        return IMPRESSUM_TEMPLATE.substitute(
            restaurant_name=info.get("salon_name", info.get("restaurant_name", "Friseursalon")),
            address=info.get("address", "Adresse wird nachgetragen"),
            phone=info.get("phone", ""),
            email=info.get("email", "info@friseursalon.de")
        )

    def _build_datenschutz(self, info: dict) -> str:
        return DATENSCHUTZ_TEMPLATE.substitute(
            restaurant_name=info.get("salon_name", info.get("restaurant_name", "Friseursalon")),
            address=info.get("address", "Adresse wird nachgetragen"),
            email=info.get("email", "info@friseursalon.de")
        )

    async def generate_texts(self, info: dict) -> dict:
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": CONTENT_PROMPT.format(
                info=json.dumps(info, ensure_ascii=False)
            )}],
            response_format={"type": "json_object"},
            temperature=0.4,
            max_tokens=800
        )
        return json.loads(response.choices[0].message.content)

    async def process(self, project: SalonProject) -> SalonProject:
        project.mark_step("content_writing")

        try:
            info = project.extracted_info
            texts = await self.generate_texts(info)

            if texts.get("salon_label"):
                info["salon_type_label"] = texts["salon_label"]

            content = GeneratedContent(
                salon_name=project.salon_name,
                tagline=texts.get("tagline", ""),
                about_text=texts.get("about_text", ""),
                opening_hours=normalize_opening_hours(info.get("opening_hours", {})),
                address=info.get("address", ""),
                phone=info.get("phone", ""),
                email=info.get("email", ""),
                seo_title=texts.get("seo_title", project.salon_name),
                seo_description=texts.get("seo_description", ""),
                impressum=self._build_impressum(info),
                datenschutz=self._build_datenschutz(info),
                language="de"
            )

            content.__dict__.update({
                "welcome_heading": texts.get("welcome_heading", ""),
                "welcome_subtext": texts.get("welcome_subtext", ""),
                "appointment_cta": texts.get("appointment_cta", "Termin buchen"),
                "contact_heading": texts.get("contact_heading", "Kontakt"),
                "footer_text": texts.get("footer_text", ""),
            })

            project.content = content
            project.mark_step("content_done")
            logger.info(f"İçerik üretildi: {project.salon_name}")

        except Exception as e:
            logger.error(f"Content Agent hatası: {e}")
            project.fail(str(e))

        return project

    async def apply_revision(self, project: SalonProject, change_request: str) -> SalonProject:
        content = project.content
        info = project.extracted_info

        current = {
            "tagline": content.tagline,
            "about_text": content.about_text,
            "address": content.address,
            "phone": content.phone,
            "email": content.email,
            "opening_hours": content.opening_hours,
            "welcome_heading": getattr(content, "welcome_heading", ""),
            "welcome_subtext": getattr(content, "welcome_subtext", ""),
            "footer_text": getattr(content, "footer_text", ""),
            "seo_title": content.seo_title,
            "seo_description": content.seo_description,
        }

        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": REVISION_PROMPT.format(
                current=json.dumps(current, ensure_ascii=False),
                request=change_request
            )}],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=2000
        )
        updated = json.loads(response.choices[0].message.content)

        content.tagline = updated.get("tagline", content.tagline)
        content.about_text = updated.get("about_text", content.about_text)
        content.address = updated.get("address", content.address)
        content.phone = updated.get("phone", content.phone)
        content.email = updated.get("email", content.email)
        content.opening_hours = normalize_opening_hours(updated.get("opening_hours", content.opening_hours))
        content.seo_title = updated.get("seo_title", content.seo_title)
        content.seo_description = updated.get("seo_description", content.seo_description)

        content.__dict__.update({
            "welcome_heading": updated.get("welcome_heading", getattr(content, "welcome_heading", "")),
            "welcome_subtext": updated.get("welcome_subtext", getattr(content, "welcome_subtext", "")),
            "footer_text": updated.get("footer_text", getattr(content, "footer_text", "")),
        })

        info["address"] = content.address
        info["phone"] = content.phone
        info["email"] = content.email
        info["opening_hours"] = content.opening_hours

        legal_info = {**info, "salon_name": project.salon_name}
        content.impressum = self._build_impressum(legal_info)
        content.datenschutz = self._build_datenschutz(legal_info)

        logger.info(f"Revizyon uygulandı: {project.salon_name}")
        return project
