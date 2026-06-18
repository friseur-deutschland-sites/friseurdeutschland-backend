"""
Template güncellemelerini yayındaki bir siteye uygular.
İçerik değişmez — site mevcut içerikle yeniden inşa edilip deploy edilir.

Kullanım: python rebuild_site.py <project_id>
"""

import asyncio
import sys

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

from config import settings
from agents.assembly_agent import AssemblyAgent
from agents.deploy_agent import DeployAgent
from utils.supabase_client import SupabaseClient


async def main(project_id: str) -> None:
    db = SupabaseClient(settings.supabase_url, settings.supabase_service_role_key)
    project = await db.get_project(project_id)
    if not project:
        print(f"Proje bulunamadı: {project_id}")
        sys.exit(1)

    print(f"Proje: {project.salon_name} ({project.template_id})")
    project.status = "in_progress"
    project.errors.clear()

    assembly = AssemblyAgent(
        github_token=settings.github_token,
        github_org=settings.github_org,
        templates_dir=str(settings.templates_dir),
        builds_dir=str(settings.builds_dir),
    )
    project = await assembly.process(project)
    if project.status == "failed":
        print(f"Assembly başarısız: {project.errors}")
        sys.exit(1)

    deploy = DeployAgent(
        vercel_token=settings.vercel_token,
        vercel_team_id=settings.vercel_team_id,
        extra_env={
            "SUPABASE_SECRET_KEY": settings.supabase_service_role_key,
            "RESEND_API_KEY": settings.resend_api_key,
            "RESEND_FROM_EMAIL": settings.resend_from_email,
            "TWILIO_ACCOUNT_SID": settings.twilio_account_sid,
            "TWILIO_AUTH_TOKEN": settings.twilio_auth_token,
            "TWILIO_FROM_NUMBER": settings.twilio_from_number,
        },
    )
    project = await deploy.process(project, settings.supabase_url, settings.supabase_publishable_key)
    await db.save_project(project)

    if project.status == "completed":
        print(f"\n✅ Güncel template yayında: {project.live_url}")
    else:
        print(f"\n❌ Başarısız: {project.errors}")
        sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Kullanım: python rebuild_site.py <project_id>")
        sys.exit(1)
    asyncio.run(main(sys.argv[1]))
