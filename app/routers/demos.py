from fastapi import APIRouter
from app.models.schemas import CreateDemoRequest
from app.services.demo_service import DemoService

router = APIRouter(prefix="/demos", tags=["demos"])

PLACEHOLDER_USER_ID = None


@router.post("/create")
def create_demo(body: CreateDemoRequest):
    service = DemoService()
    return service.create_demo_job(body, PLACEHOLDER_USER_ID)


@router.get("/{job_id}")
def get_demo_status(job_id: str):
    service = DemoService()
    return service.get_demo_job(job_id, PLACEHOLDER_USER_ID)


@router.get("/{job_id}/steps")
def get_demo_steps(job_id: str):
    service = DemoService()
    return service.get_demo_steps(job_id, PLACEHOLDER_USER_ID)
