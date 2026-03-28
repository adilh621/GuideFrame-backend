from pydantic import BaseModel
from typing import Optional


class CreateDemoRequest(BaseModel):
    project_name: str
    product_url: str
    prompt: str
    goal: Optional[str] = None
    audience: Optional[str] = None
    duration_preference: Optional[int] = None


class DemoJobResponse(BaseModel):
    id: str
    status: str
    created_at: str
    project_name: str | None
    product_url: str | None
    prompt: str


class DemoStepResponse(BaseModel):
    id: str
    step_order: int
    action_type: str
    instruction: str
    status: str
