from fastapi import HTTPException
from app.database import get_supabase
from app.models.schemas import CreateDemoRequest, DemoJobResponse, DemoStepResponse
from app.services.planner_service import PlannerService


class DemoService:
    def __init__(self):
        self.supabase = get_supabase()

    def create_demo_job(self, request: CreateDemoRequest, user_id: str) -> DemoJobResponse:
        try:
            # Find or create project
            project_res = (
                self.supabase.table("projects")
                .select("*")
                # .eq("user_id", user_id)
                .eq("base_url", request.product_url)
                .execute()
            )
            if project_res.data:
                project = project_res.data[0]
            else:
                create_project_res = (
                    self.supabase.table("projects")
                    .insert({"name": request.project_name, "base_url": request.product_url})
                    .execute()
                )
                project = create_project_res.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to find or create project: {e}")

        try:
            job_res = (
                self.supabase.table("demo_jobs")
                .insert({
                    "project_id": project["id"],
                    "prompt": request.prompt,
                    "goal": request.goal,
                    "audience": request.audience,
                    "duration_preference": request.duration_preference,
                    "status": "pending",
                })
                .execute()
            )
            job = job_res.data[0]
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to create demo job: {e}")

        PlannerService().generate_demo_steps(
            job_id=job["id"],
            product_url=request.product_url,
            prompt=request.prompt,
            goal=request.goal,
            audience=request.audience,
            duration_preference=request.duration_preference,
        )

        return DemoJobResponse(
            id=job["id"],
            status=job["status"],
            created_at=str(job["created_at"]),
            project_name=project.get("name"),
            product_url=project.get("base_url"),
            prompt=job["prompt"],
        )

    def get_demo_job(self, job_id: str, user_id: str) -> DemoJobResponse:
        try:
            res = (
                self.supabase.table("demo_jobs")
                .select("*, projects(name, base_url)")
                .eq("id", job_id)
                # .eq("user_id", user_id)
                .execute()
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to query demo job: {e}")

        if not res.data:
            raise HTTPException(status_code=404, detail="Demo job not found")

        job = res.data[0]
        project = job.get("projects") or {}

        return DemoJobResponse(
            id=job["id"],
            status=job["status"],
            created_at=str(job["created_at"]),
            project_name=project.get("name"),
            product_url=project.get("base_url"),
            prompt=job["prompt"],
        )

    def get_demo_steps(self, job_id: str, user_id: str) -> list[DemoStepResponse]:
        # Verify job ownership
        try:
            job_res = (
                self.supabase.table("demo_jobs")
                .select("id")
                .eq("id", job_id)
                # .eq("user_id", user_id)
                .execute()
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to verify demo job: {e}")

        if not job_res.data:
            raise HTTPException(status_code=404, detail="Demo job not found")

        try:
            steps_res = (
                self.supabase.table("demo_steps")
                .select("*")
                .eq("demo_job_id", job_id)
                .order("step_order", desc=False)
                .execute()
            )
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to query demo steps: {e}")

        return [
            DemoStepResponse(
                id=s["id"],
                step_order=s["step_order"],
                action_type=s["action_type"],
                instruction=s["instruction"],
                status=s["status"],
            )
            for s in steps_res.data
        ]
