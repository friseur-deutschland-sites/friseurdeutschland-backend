"""
Agent 2 — Image Analysis & Processing
Görev: Fotoğrafları analiz et, kategorize et, optimize et. Eksik görsel varsa DALL-E ile üret.
Modeller: GPT-4o Vision (analiz), PIL (işleme), DALL-E 3 (sadece eksik görsel için)
"""

import logging
import base64
import json
from pathlib import Path
from io import BytesIO

from openai import AsyncOpenAI
from PIL import Image, ImageEnhance, ImageFilter

from models.state import RestaurantProject, ProcessedImage

logger = logging.getLogger(__name__)


IMAGE_ANALYSIS_PROMPT = """Bu restoran fotoğraflarını analiz et.

Her fotoğraf için şunları belirle:
1. Kategori: hero (ana banner), food (yemek), interior (iç mekan), exterior (dış mekan), logo, staff (personel), menu (menü kartı)
2. Kalite: 1-5 arası (5 = mükemmel)
3. Kırpma önerisi: "crop_top", "crop_center", "crop_face", "keep_full"
4. Açıklama: 1 cümle (Almanca)
5. Web kullanım uygunluğu: true/false

JSON formatında döndür:
{{
  "images": [
    {{
      "index": 0,
      "category": "...",
      "quality": 4,
      "crop": "crop_center",
      "description": "...",
      "web_ready": true
    }}
  ],
  "missing_categories": ["hero"],
  "summary": "..."
}}"""


DALLE_PROMPTS = {
    "hero": "Professional restaurant hero banner photo, warm atmosphere, empty elegant dining room, soft lighting, high quality photography, --ar 16:9",
    "food": "Professional food photography, restaurant dish on elegant plate, shallow depth of field, restaurant ambiance, high quality",
    "interior": "Modern restaurant interior, elegant dining room, warm lighting, professional photography",
    "exterior": "Restaurant exterior storefront, evening lighting, welcoming entrance, professional photography"
}

TARGET_SIZES = {
    "hero": (1920, 1080),
    "food": (800, 600),
    "interior": (1200, 800),
    "exterior": (1200, 800),
    "logo": (400, 400),
    "staff": (600, 800),
    "menu": (1000, 1400),
}


class ImageAgent:
    def __init__(self, openai_api_key: str, output_dir: str = "./builds"):
        self.client = AsyncOpenAI(api_key=openai_api_key)
        self.output_dir = Path(output_dir)

    def _encode_image(self, path: str) -> str:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _get_mime(self, path: str) -> str:
        ext = Path(path).suffix.lower()
        return {"jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
                ".webp": "image/webp"}.get(ext, "image/jpeg")

    async def analyze_images(self, photo_paths: list[str]) -> dict:
        """GPT-4o Vision ile fotoğrafları analiz eder."""
        messages = [{"role": "user", "content": [{"type": "text", "text": IMAGE_ANALYSIS_PROMPT}]}]

        for path in photo_paths[:10]:  # max 10 fotoğraf
            try:
                encoded = self._encode_image(path)
                mime = self._get_mime(path)
                messages[0]["content"].append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime};base64,{encoded}", "detail": "low"}
                })
            except Exception as e:
                logger.warning(f"Fotoğraf okunamadı ({path}): {e}")

        response = await self.client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            response_format={"type": "json_object"},
            max_tokens=1000
        )
        return json.loads(response.choices[0].message.content)

    def process_image(self, input_path: str, category: str, crop_hint: str, output_path: str) -> ProcessedImage:
        """PIL ile fotoğrafı optimize eder ve boyutlandırır."""
        img = Image.open(input_path).convert("RGB")
        target_w, target_h = TARGET_SIZES.get(category, (1200, 800))
        ratio = max(target_w / img.width, target_h / img.height)
        new_w = int(img.width * ratio)
        new_h = int(img.height * ratio)
        img = img.resize((new_w, new_h), Image.LANCZOS)

        left = (new_w - target_w) // 2
        top = (new_h - target_h) // 2
        if crop_hint == "crop_top":
            top = 0
        img = img.crop((left, top, left + target_w, top + target_h))

        # Hafif iyileştirme
        img = ImageEnhance.Sharpness(img).enhance(1.1)
        img = ImageEnhance.Contrast(img).enhance(1.05)

        img.save(output_path, "WEBP", quality=85, optimize=True)

        return ProcessedImage(
            original_path=input_path,
            processed_path=output_path,
            category=category,
            width=target_w,
            height=target_h
        )

    async def generate_placeholder(self, category: str, restaurant_name: str, output_path: str) -> ProcessedImage:
        """Eksik kritik görsel için gpt-image-1 ile placeholder üretir."""
        prompt = f"{DALLE_PROMPTS.get(category, DALLE_PROMPTS['interior'])}, restaurant named {restaurant_name}"

        response = await self.client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size="1536x1024" if category == "hero" else "1024x1024",
            quality="medium",
            n=1
        )
        # gpt-image-1 sonucu base64 döner (URL yok)
        img_bytes = base64.b64decode(response.data[0].b64_json)

        img = Image.open(BytesIO(img_bytes)).convert("RGB")
        img.save(output_path, "WEBP", quality=85)
        target_w, target_h = TARGET_SIZES.get(category, (1200, 800))
        logger.info(f"DALL-E placeholder oluşturuldu: {category}")

        return ProcessedImage(
            original_path="dalle_generated",
            processed_path=output_path,
            category=category,
            width=target_w,
            height=target_h,
            description=f"AI generated {category}"
        )

    async def process(self, project: RestaurantProject) -> RestaurantProject:
        """Ana işlem akışı."""
        project.mark_step("image_processing")

        output_dir = self.output_dir / project.project_id / "images"
        output_dir.mkdir(parents=True, exist_ok=True)

        try:
            processed = []

            # Telegram'dan yüklenen logo — analiz atlanır, direkt işlenir
            logo_src = project.extracted_info.get("logo_photo_path", "")
            if logo_src and Path(logo_src).exists():
                logo_out = str(output_dir / "logo_0.webp")
                pi = self.process_image(logo_src, "logo", "crop_center", logo_out)
                pi.description = "Logo vom Kunden hochgeladen"
                processed.append(pi)

            # Sadece var olan görsel dosyaları (eski fotoğraflar silinmiş olabilir)
            photo_paths = [p for p in project.raw_photo_paths
                           if Path(p).suffix.lower() in [".jpg", ".jpeg", ".png", ".webp"]
                           and Path(p).exists()]

            if not photo_paths and not processed:
                project.fail("Hiç fotoğraf bulunamadı.")
                return project

            if not photo_paths:
                # Sadece logo var, analiz gerekmiyor
                project.processed_images = processed
                project.mark_step("image_done")
                return project

            analysis = await self.analyze_images(photo_paths)
            project.image_analysis = analysis

            for item in analysis.get("images", []):
                idx = item.get("index", 0)
                if idx >= len(photo_paths) or not item.get("web_ready", True):
                    continue
                category = item.get("category", "interior")
                if category == "logo" and any(p.category == "logo" for p in processed):
                    # Telegram logosu zaten var, AI tespitini atla
                    continue
                crop = item.get("crop", "crop_center")
                output_path = str(output_dir / f"{category}_{idx}.webp")
                pi = self.process_image(photo_paths[idx], category, crop, output_path)
                pi.description = item.get("description", "")
                processed.append(pi)

            # Eksik kritik kategoriler için AI görsel üretimi.
            # Üretim başarısız olursa pipeline DURMAZ — template'ler görselsiz
            # duruma karşı zaten fallback tasarıma sahip.
            existing_cats = {pi.category for pi in processed}
            for missing_cat in analysis.get("missing_categories", []):
                if missing_cat in ["hero", "food"] and missing_cat not in existing_cats:
                    output_path = str(output_dir / f"{missing_cat}_generated.webp")
                    try:
                        pi = await self.generate_placeholder(missing_cat, project.restaurant_name, output_path)
                        processed.append(pi)
                    except Exception as e:
                        logger.warning(f"Placeholder üretilemedi ({missing_cat}), görselsiz devam: {e}")

            project.processed_images = processed
            project.mark_step("image_done")
            logger.info(f"Toplam işlenen görsel: {len(processed)}")

        except Exception as e:
            logger.error(f"Image Agent hatası: {e}")
            project.fail(str(e))

        return project
