"""
Agent 6 — Deploy Agent
Görev: Vercel API ile proje oluştur, GitHub'dan deploy et, domain bağla, SSL aktif et.
"""

import asyncio
import logging
import secrets

import httpx

from models.state import SalonProject
from utils.slug import slugify

logger = logging.getLogger(__name__)

VERCEL_API = "https://api.vercel.com"


class DeployAgent:
    def __init__(self, vercel_token: str, vercel_team_id: str = "", extra_env: dict | None = None):
        self.token = vercel_token
        self.team_id = vercel_team_id
        # Sitelerin API route'larında kullanılacak sunucu tarafı gizli değişkenler
        # (NEXT_PUBLIC_ değildir, tarayıcıya gitmez)
        self.extra_env = extra_env or {}

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json"
        }

    def _team_params(self) -> dict:
        return {"teamId": self.team_id} if self.team_id else {}

    async def create_project(self, repo_url: str, project_name: str) -> str:
        """Vercel'de yeni proje oluşturur ve GitHub'a bağlar."""
        repo_parts = repo_url.rstrip(".git").split("/")
        repo_name = "/".join(repo_parts[-2:])  # org/repo

        payload = {
            "name": project_name[:32],
            "framework": "nextjs",
            "gitRepository": {
                "type": "github",
                "repo": repo_name
            },
            "buildCommand": "npm run build",
            "outputDirectory": ".next",
            "installCommand": "npm install",
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{VERCEL_API}/v10/projects",
                headers=self._headers(),
                params=self._team_params(),
                json=payload
            )

            # Aynı isimde proje zaten varsa (önceki deneme yarıda kalmış olabilir)
            # hata vermek yerine mevcut projeyi kullan.
            if response.status_code == 409 and "already exists" in response.text:
                existing = await client.get(
                    f"{VERCEL_API}/v9/projects/{payload['name']}",
                    headers=self._headers(),
                    params=self._team_params(),
                )
                if existing.status_code == 200:
                    project_id = existing.json().get("id", "")
                    logger.info(f"Vercel projesi zaten var, kullanılıyor: {project_id}")
                    return project_id

            if response.status_code >= 400:
                # Hata gövdesi teşhis için kritik (örn. repo_owned_by_org)
                raise RuntimeError(f"Vercel proje oluşturulamadı ({response.status_code}): {response.text[:300]}")

        data = response.json()
        project_id = data.get("id", "")
        logger.info(f"Vercel projesi oluşturuldu: {project_id}")
        return project_id

    async def trigger_deployment(self, project_id: str) -> tuple[str, str]:
        """GitHub'daki son commit'i deploy eder."""
        async with httpx.AsyncClient(timeout=30) as client:
            # gitSource için projeye bağlı GitHub repo'nun sayısal ID'si zorunlu
            proj_response = await client.get(
                f"{VERCEL_API}/v9/projects/{project_id}",
                headers=self._headers(),
                params=self._team_params(),
            )
            repo_id = proj_response.json().get("link", {}).get("repoId")
            if not repo_id:
                raise RuntimeError(f"Projenin GitHub bağlantısı bulunamadı: {project_id}")

            response = await client.post(
                f"{VERCEL_API}/v13/deployments",
                headers=self._headers(),
                params=self._team_params(),
                json={
                    "name": project_id,
                    "project": project_id,
                    "target": "production",
                    "gitSource": {"type": "github", "repoId": repo_id, "ref": "main"}
                }
            )
            if response.status_code >= 400:
                raise RuntimeError(f"Deployment tetiklenemedi ({response.status_code}): {response.text[:300]}")

        data = response.json()
        deployment_id = data.get("id", "")
        deployment_url = data.get("url", "")
        logger.info(f"Deploy başlatıldı: {deployment_url}")
        return deployment_id, deployment_url

    async def wait_for_deployment(self, deployment_id: str, timeout_sec: int = 300) -> bool:
        """Deploy tamamlanana kadar bekler."""
        elapsed = 0
        async with httpx.AsyncClient(timeout=15) as client:
            while elapsed < timeout_sec:
                await asyncio.sleep(15)
                elapsed += 15

                response = await client.get(
                    f"{VERCEL_API}/v13/deployments/{deployment_id}",
                    headers=self._headers(),
                    params=self._team_params()
                )
                state = response.json().get("readyState", "")
                logger.info(f"Deploy durumu: {state} ({elapsed}s)")

                if state == "READY":
                    return True
                if state in ["ERROR", "CANCELED"]:
                    logger.error(f"Deploy başarısız: {state}")
                    return False

        return False

    async def add_domain(self, project_id: str, domain: str) -> bool:
        """Satın alınan domain'i Vercel projesine bağlar."""
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{VERCEL_API}/v10/projects/{project_id}/domains",
                headers=self._headers(),
                params=self._team_params(),
                json={"name": domain}
            )
            data = response.json()

        if "error" in data:
            error = data["error"]
            # Güncelleme senaryosu: domain zaten BU projeye bağlı — sorun değil
            if error.get("code") == "domain_already_in_use" and error.get("projectId") == project_id:
                logger.info(f"Domain zaten bu projeye bağlı: {domain}")
                return True
            logger.error(f"Domain eklenemedi: {error}")
            return False

        logger.info(f"Domain bağlandı: {domain}")
        return True

    async def configure_env_vars(self, project_id: str, env_vars: dict) -> None:
        """Vercel projesine environment variable ekler."""
        payload = [
            {"key": k, "value": v, "target": ["production"], "type": "plain"}
            for k, v in env_vars.items()
        ]
        async with httpx.AsyncClient(timeout=30) as client:
            await client.post(
                f"{VERCEL_API}/v10/projects/{project_id}/env",
                headers=self._headers(),
                params=self._team_params(),
                json=payload
            )

    async def process(self, project: SalonProject, supabase_url: str, supabase_anon_key: str) -> SalonProject:
        """Ana işlem akışı."""
        project.mark_step("deployment")

        try:
            project_name = slugify(project.salon_name, max_length=30)

            # Vercel projesi oluştur
            vercel_project_id = await self.create_project(
                project.github_repo_url, project_name
            )
            project.vercel_project_id = vercel_project_id

            # Admin paneli şifresi (siteye env olarak gider, sahibine Telegram'dan iletilir)
            admin_key = project.extracted_info.get("admin_panel_key") or secrets.token_hex(4)
            project.extracted_info["admin_panel_key"] = admin_key

            # Environment variables ekle
            env_vars = {
                "NEXT_PUBLIC_PROJECT_ID": project.project_id,
                "NEXT_PUBLIC_SUPABASE_URL": supabase_url,
                "NEXT_PUBLIC_SUPABASE_ANON_KEY": supabase_anon_key,
                "ADMIN_PANEL_KEY": admin_key,
                **self.extra_env,
            }
            await self.configure_env_vars(vercel_project_id, env_vars)

            # Deploy başlat ve bekle
            deployment_id, deployment_url = await self.trigger_deployment(vercel_project_id)
            project.deployment_url = f"https://{deployment_url}"

            ready = await self.wait_for_deployment(deployment_id)
            if not ready:
                project.fail("Vercel deploy zaman aşımına uğradı veya başarısız oldu.")
                return project

            # Domain bağla (domain satın alındıysa veya subdomain atandıysa)
            if project.purchased_domain:
                await self.add_domain(vercel_project_id, project.purchased_domain)
                if project.domain_preference == "own_domain":
                    await self.add_domain(vercel_project_id, f"www.{project.purchased_domain}")
                project.live_url = f"https://{project.purchased_domain}"
            else:
                project.live_url = project.deployment_url

            project.complete()
            logger.info(f"Site yayında: {project.live_url}")

        except Exception as e:
            logger.error(f"Deploy Agent hatası: {e}")
            project.fail(str(e))

        return project
