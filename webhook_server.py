"""
Webhook Server — Portal'dan gelen pipeline tetikleyicisini dinler.

Çalıştırma:
    python webhook_server.py

Ortam değişkenleri (.env):
    SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY
    OPENAI_API_KEY
    TELEGRAM_BOT_TOKEN, ADMIN_TELEGRAM_CHAT_ID
    PIPELINE_WEBHOOK_SECRET   (portalda da aynı değer olmalı)
    VERCEL_TOKEN, GITHUB_TOKEN (deploy için)
    PORT (opsiyonel, varsayılan 8090)
"""

import asyncio
import logging
import os
import sys

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from pydantic import BaseModel

# Proje kök dizini sys.path'e ekle
sys.path.insert(0, os.path.dirname(__file__))

load_dotenv()

from agents.orchestrator import Orchestrator
from agents.input_agent import InputAgent
from agents.image_agent import ImageAgent
from agents.content_agent import ContentAgent
from agents.assembly_agent import AssemblyAgent
from agents.domain_agent import DomainAgent
from agents.deploy_agent import DeployAgent
from utils.supabase_client import SupabaseClient
from utils.notifications import NotificationService

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger(__name__)

WEBHOOK_SECRET = os.getenv("PIPELINE_WEBHOOK_SECRET", "")
SUPABASE_URL = os.getenv("SUPABASE_URL", "")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")

app = FastAPI(title="RestaurantAI Pipeline Webhook")

# Singleton orchestrator — uygulama başlarken bir kez oluştur
_orchestrator: Orchestrator | None = None


def get_orchestrator() -> Orchestrator:
    global _orchestrator
    if _orchestrator is None:
        db = SupabaseClient(SUPABASE_URL, SUPABASE_KEY)
        notifier = NotificationService(
            bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            admin_chat_id=os.getenv("ADMIN_TELEGRAM_CHAT_ID", ""),
        )
        _orchestrator = Orchestrator(
            input_agent=InputAgent(),
            image_agent=ImageAgent(),
            content_agent=ContentAgent(),
            assembly_agent=AssemblyAgent(),
            domain_agent=DomainAgent(),
            deploy_agent=DeployAgent(),
            db=db,
            notifier=notifier,
            supabase_url=SUPABASE_URL,
            supabase_anon_key=os.getenv("SUPABASE_ANON_KEY", ""),
        )
    return _orchestrator


class TriggerRequest(BaseModel):
    project_id: str


async def _run_pipeline(project_id: str) -> None:
    try:
        orchestrator = get_orchestrator()
        await orchestrator.run_from_portal(project_id)
    except Exception as e:
        logger.exception(f"Pipeline hatası [{project_id}]: {e}")


@app.post("/trigger-pipeline")
async def trigger_pipeline(
    body: TriggerRequest,
    background_tasks: BackgroundTasks,
    x_pipeline_secret: str = Header(default=""),
):
    if not WEBHOOK_SECRET or x_pipeline_secret != WEBHOOK_SECRET:
        raise HTTPException(status_code=401, detail="Geçersiz secret.")

    logger.info(f"Pipeline tetiklendi: {body.project_id}")
    background_tasks.add_task(_run_pipeline, body.project_id)
    return {"ok": True, "project_id": body.project_id}


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8090"))
    logger.info(f"Webhook server başlıyor — port {port}")
    uvicorn.run(app, host="0.0.0.0", port=port)
