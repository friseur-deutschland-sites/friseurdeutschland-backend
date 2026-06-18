"""
Agent 4 — Website Assembly
Görev: Seçilen template'e içerik ve görselleri yerleştir. GitHub'a push et.
Model gerektirmez — dosya operasyonları ve GitHub API.
"""

import base64
import json
import logging
import shutil
import subprocess
import uuid
from pathlib import Path

import httpx

from models.state import SalonProject
from utils.slug import slugify

logger = logging.getLogger(__name__)


class AssemblyAgent:
    def __init__(self, github_token: str, github_org: str, templates_dir: str, builds_dir: str, openai_api_key: str = ""):
        self.github_token = github_token
        self.github_org = github_org
        self.templates_dir = Path(templates_dir)
        self.builds_dir = Path(builds_dir)
        self.openai_api_key = openai_api_key

    async def _generate_logo(self, salon_name: str, style_hint: str = "") -> bytes | None:
        """DALL-E 3 ile minimal salon logosu üretir. Hata durumunda None döner."""
        if not self.openai_api_key:
            return None
        prompt = (
            f"A minimal, professional logo for a hair salon named '{salon_name}'. "
            f"Simple icon + elegant typography, white background, SVG-style flat design. "
            f"No realistic photo, no gradients. {style_hint}"
        )
        try:
            async with httpx.AsyncClient(timeout=60) as client:
                resp = await client.post(
                    "https://api.openai.com/v1/images/generations",
                    headers={"Authorization": f"Bearer {self.openai_api_key}"},
                    json={
                        "model": "dall-e-3",
                        "prompt": prompt,
                        "size": "1024x1024",
                        "response_format": "b64_json",
                        "quality": "standard",
                        "n": 1,
                    },
                )
                if resp.status_code == 200:
                    b64 = resp.json()["data"][0]["b64_json"]
                    return base64.b64decode(b64)
        except Exception as e:
            logger.warning(f"Logo üretimi başarısız: {e}")
        return None

    def _resolve_template(self, template_id: str) -> Path:
        """Template klasörünü bulur; yoksa aynı tipin _01'ine, o da yoksa
        basic_01'e geri düşer (henüz tüm template'ler hazır olmayabilir)."""
        candidates = [template_id]
        site_type = template_id.rsplit("_", 1)[0]
        candidates.append(f"{site_type}_01")
        candidates.append("basic_01")

        for candidate in candidates:
            path = self.templates_dir / candidate
            if path.exists():
                if candidate != template_id:
                    logger.warning(f"Template '{template_id}' yok, '{candidate}' kullanılıyor.")
                return path

        raise FileNotFoundError(f"Hiçbir template bulunamadı (denenen: {candidates})")

    def _copy_template(self, template_id: str, target_dir: Path) -> None:
        template_path = self._resolve_template(template_id)
        shutil.copytree(
            str(template_path), str(target_dir), dirs_exist_ok=True,
            # Yerel test artıkları build'e taşınmasın (Vercel zaten npm install yapıyor)
            ignore=shutil.ignore_patterns("node_modules", ".next", ".env.local"),
        )

    def _copy_images(self, project: SalonProject, target_dir: Path) -> dict:
        """İşlenmiş görselleri public/images klasörüne kopyalar."""
        images_dir = target_dir / "public" / "images"
        images_dir.mkdir(parents=True, exist_ok=True)

        image_map = {}
        for img in project.processed_images:
            src = Path(img.processed_path)
            if src.exists():
                dest = images_dir / src.name
                shutil.copy2(str(src), str(dest))
                image_map[img.category] = f"/images/{src.name}"

        return image_map

    async def _ensure_logo(self, project: SalonProject, target_dir: Path, image_map: dict) -> dict:
        """Logo yoksa DALL-E ile üretir ve image_map'e ekler."""
        if "logo" in image_map:
            return image_map

        has_logo = any(img.category == "logo" for img in project.processed_images)
        if has_logo:
            return image_map

        logger.info(f"Logo bulunamadı, DALL-E ile üretiliyor: {project.salon_name}")
        logo_bytes = await self._generate_logo(project.salon_name)
        if logo_bytes:
            images_dir = target_dir / "public" / "images"
            images_dir.mkdir(parents=True, exist_ok=True)
            logo_path = images_dir / f"logo_{uuid.uuid4().hex[:8]}.png"
            logo_path.write_bytes(logo_bytes)
            image_map["logo"] = f"/images/{logo_path.name}"
            logger.info(f"Logo üretildi: {logo_path.name}")

        return image_map

    def _inject_content(self, target_dir: Path, project: SalonProject, image_map: dict) -> None:
        """site-data.json dosyasını içerik ile doldurur."""
        data_file = target_dir / "src" / "data" / "site-data.json"
        data_file.parent.mkdir(parents=True, exist_ok=True)

        content = project.content
        info = project.extracted_info

        site_data = {
            "salon": {
                "name": content.salon_name,
                "tagline": content.tagline,
                "about": content.about_text,
                "phone": content.phone,
                "email": content.email,
                "address": content.address,
                "openingHours": content.opening_hours,
                "salonType": info.get("salon_type", "unisex"),
                "salonTypeLabel": info.get("salon_type_label", "Friseursalon"),
                "styleLevel": info.get("style_level", "mid"),
            },
            "seo": {
                "title": content.seo_title,
                "description": content.seo_description,
            },
            "content": {
                "welcomeHeading": getattr(content, "welcome_heading", ""),
                "welcomeSubtext": getattr(content, "welcome_subtext", ""),
                "appointmentCta": getattr(content, "appointment_cta", "Termin buchen"),
                "contactHeading": getattr(content, "contact_heading", "Kontakt"),
                "footerText": getattr(content, "footer_text", ""),
            },
            "images": image_map,
            "legal": {
                "impressum": content.impressum,
                "datenschutz": content.datenschutz,
            }
        }

        with open(data_file, "w", encoding="utf-8") as f:
            json.dump(site_data, f, ensure_ascii=False, indent=2)

    def _inject_supabase_config(self, target_dir: Path, project_id: str) -> None:
        """Supabase proje ID'sini env dosyasına yazar."""
        env_file = target_dir / ".env.local"
        env_content = f"""NEXT_PUBLIC_PROJECT_ID={project_id}
NEXT_PUBLIC_SUPABASE_URL=${{SUPABASE_URL}}
NEXT_PUBLIC_SUPABASE_ANON_KEY=${{SUPABASE_ANON_KEY}}
"""
        env_file.write_text(env_content)

    async def create_github_repo(self, repo_name: str) -> str:
        """GitHub'da yeni private repo oluşturur."""
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"https://api.github.com/orgs/{self.github_org}/repos",
                headers={
                    "Authorization": f"Bearer {self.github_token}",
                    "Accept": "application/vnd.github+json"
                },
                json={
                    "name": repo_name,
                    # Vercel Hobby planı org'a ait PRIVATE repo'ları desteklemiyor.
                    # Sitedeki tüm bilgiler zaten herkese açık; secret repo'ya girmiyor.
                    "private": False,
                    "auto_init": False,
                    "description": f"Friseursalon website - {repo_name}"
                }
            )
            if response.status_code not in [201, 422]:
                response.raise_for_status()

            data = response.json()
            return data.get("clone_url", f"https://github.com/{self.github_org}/{repo_name}.git")

    def _git_push(self, target_dir: Path, repo_url: str, github_token: str) -> None:
        """Kodu GitHub'a push eder."""
        auth_url = repo_url.replace("https://", f"https://{github_token}@")
        # Commit kimliği -c ile veriliyor — makinede global git config olması gerekmez.
        # Push, isimli remote yerine doğrudan URL'e yapılır — eski çalıştırmalardan
        # kalan "origin" farklı bir repo'yu gösteriyor olabilir.
        identity = ["-c", "user.name=FriseurAI Bot", "-c", "user.email=bot@friseurdeutschland.de"]
        cmds = [
            ["git", "init"],
            ["git", "add", "-A"],
            ["git", *identity, "commit", "-m", "Update by FriseurAI"],
            ["git", "branch", "-M", "main"],
            ["git", "push", auth_url, "main", "--force"],
        ]
        for cmd in cmds:
            result = subprocess.run(cmd, cwd=str(target_dir), capture_output=True, text=True)
            if result.returncode != 0 and "nothing to commit" not in result.stderr:
                logger.warning(f"Git komutu: {' '.join(cmd)} → {result.stderr}")

    async def process(self, project: SalonProject) -> SalonProject:
        project.mark_step("assembly")

        try:
            if project.github_repo_url:
                repo_name = project.github_repo_url.removesuffix(".git").rsplit("/", 1)[-1]
            else:
                repo_name = slugify(project.salon_name, max_length=40) + f"-{project.project_id[:8]}"
            target_dir = self.builds_dir / project.project_id / "site"

            # Template kopyala
            self._copy_template(project.template_id, target_dir)

            # Görselleri kopyala
            image_map = self._copy_images(project, target_dir)

            # Logo yoksa DALL-E ile üret
            image_map = await self._ensure_logo(project, target_dir, image_map)

            # İçerik yerleştir
            self._inject_content(target_dir, project, image_map)
            self._inject_supabase_config(target_dir, project.project_id)

            # GitHub repo oluştur ve push et
            repo_url = await self.create_github_repo(repo_name)
            self._git_push(target_dir, repo_url, self.github_token)

            project.build_path = str(target_dir)
            project.github_repo_url = repo_url
            project.mark_step("assembly_done")
            logger.info(f"Site GitHub'a push edildi: {repo_url}")

        except Exception as e:
            logger.error(f"Assembly Agent hatası: {e}")
            project.fail(str(e))

        return project
