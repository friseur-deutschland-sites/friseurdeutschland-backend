"""
Yarıda kalan bir projenin deploy adımını tek seferlik devam ettirir.
Kullanım: python resume_deploy.py <project_id>
"""

import asyncio
import sys

from config import settings
from agents.deploy_agent import DeployAgent
from utils.supabase_client import SupabaseClient


async def main(project_id: str) -> None:
    db = SupabaseClient(settings.supabase_url, settings.supabase_service_role_key)
    project = await db.get_project(project_id)
    if not project:
        print(f"Proje bulunamadı: {project_id}")
        sys.exit(1)

    print(f"Proje: {project.restaurant_name}")
    print(f"Repo: {project.github_repo_url}")
    print(f"Hedef adres: {project.purchased_domain}")

    project.status = "in_progress"
    project.errors.clear()

    deploy_agent = DeployAgent(
        vercel_token=settings.vercel_token,
        vercel_team_id=settings.vercel_team_id,
    )
    project = await deploy_agent.process(
        project, settings.supabase_url, settings.supabase_publishable_key
    )

    await db.save_project(project)

    if project.status == "completed":
        print(f"\n✅ SİTE YAYINDA: {project.live_url}")
    else:
        print(f"\n❌ Başarısız: {project.errors}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python resume_deploy.py <project_id>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1]))
