from fastapi import APIRouter
from app.config import settings
from app.database import get_supabase

router = APIRouter()


@router.get("/health")
def health_check():
    supabase_connected = False
    try:
        client = get_supabase()
        client.table("demo_jobs").select("id").limit(1).execute()
        supabase_connected = True
    except Exception:
        supabase_connected = False

    return {
        "status": "ok",
        "environment": settings.ENVIRONMENT,
        "supabase": {"connected": supabase_connected},
    }
