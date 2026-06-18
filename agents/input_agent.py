"""
Agent 1 — Input Processing
Görev: Sesli mesajı metne çevir, salon bilgilerini çıkar, template seç.
Modeller: Whisper (ses), GPT-4o-mini (analiz) — düşük maliyet
"""

import json
import logging
from pathlib import Path

from openai import AsyncOpenAI
from models.state import SalonProject

logger = logging.getLogger(__name__)


EXTRACTION_PROMPT = """Sen bir kuaför salonu web sitesi asistanısın.
Aşağıdaki metni analiz et ve JSON formatında bilgileri çıkar.

Metin: {text}

JSON formatı (sadece JSON döndür, açıklama ekleme):
{{
  "salon_name": "...",
  "address": "...",
  "phone": "...",
  "email": "...",
  "opening_hours": {{
    "monday": "...",
    "tuesday": "...",
    "wednesday": "...",
    "thursday": "...",
    "friday": "...",
    "saturday": "...",
    "sunday": "..."
  }},
  "salon_type": "damen|herren|unisex",
  "style_level": "budget|mid|premium",
  "special_features": [],
  "language": "de|tr|en",
  "additional_notes": "..."
}}

salon_type belirleme kuralları:
- "damen": Sadece bayan müşteri alıyor
- "herren": Sadece erkek/barbershop
- "unisex": Her iki cinsiyet de hizmet alıyor

Eksik bilgiler için boş string bırak."""


TEMPLATE_SELECTION_PROMPT = """Aşağıdaki kuaför salonu bilgilerine göre en uygun template'i seç.

Salon bilgileri: {info}

Mevcut template'ler:
- appointment_01: Açık pembe-krem, ince sans-serif. Damen Salon veya unisex feminen estetik için.
- appointment_02: Koyu zemin, altın vurgular, serif. Üst segment lüks salon veya premium unisex için.
- appointment_03: Koyu lacivert-beyaz, vintage erkek berber estetiği. Herren / Barbershop için.
- appointment_04: Açık yeşil-bej, organik his, minimal. Doğal ürün kullanan veya butik salon için.
- appointment_05: Saf siyah-beyaz, güçlü tipografi, çok minimal. Modern ve premium her türlü salon için.

Sadece template ID döndür (örnek: appointment_03)"""


class InputAgent:
    def __init__(self, openai_api_key: str):
        self.client = AsyncOpenAI(api_key=openai_api_key)

    async def transcribe_voice(self, audio_path: str) -> str:
        with open(audio_path, "rb") as audio_file:
            transcript = await self.client.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file,
                response_format="text"
            )
        logger.info(f"Ses transkribe edildi: {len(transcript)} karakter")
        return transcript

    async def extract_info(self, text: str) -> dict:
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": EXTRACTION_PROMPT.format(text=text)}],
            response_format={"type": "json_object"},
            temperature=0.1,
            max_tokens=800
        )
        return json.loads(response.choices[0].message.content)

    async def select_template(self, extracted_info: dict) -> str:
        response = await self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": TEMPLATE_SELECTION_PROMPT.format(
                info=json.dumps(extracted_info, ensure_ascii=False)
            )}],
            temperature=0.1,
            max_tokens=20
        )
        template_id = response.choices[0].message.content.strip()
        if not template_id.startswith("appointment_"):
            template_id = "appointment_01"
        return template_id

    async def process(self, project: SalonProject) -> SalonProject:
        project.mark_step("input_processing")
        project.status = "in_progress"

        try:
            description = project.raw_description
            if not description and project.raw_photo_paths:
                for path in project.raw_photo_paths:
                    if Path(path).suffix.lower() in [".ogg", ".mp3", ".wav", ".m4a", ".oga"]:
                        description = await self.transcribe_voice(path)
                        project.transcribed_text = description
                        break

            if not description:
                project.fail("Açıklama veya sesli mesaj bulunamadı.")
                return project

            extracted = await self.extract_info(description)
            project.extracted_info = extracted
            project.salon_name = extracted.get("salon_name", "Friseursalon")
            project.input_language = extracted.get("language", "de")

            project.template_id = await self.select_template(extracted)
            logger.info(f"Template seçildi: {project.template_id}")

            project.mark_step("input_done")

        except Exception as e:
            logger.error(f"Input Agent hatası: {e}")
            project.fail(str(e))

        return project
