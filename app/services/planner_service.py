import json
import anthropic
from fastapi import HTTPException
from app.config import settings
from app.database import get_supabase


class PlannerService:
    def __init__(self):
        self.supabase = get_supabase()
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def generate_demo_steps(
        self,
        job_id: str,
        product_url: str,
        prompt: str,
        goal: str | None,
        audience: str | None,
        duration_preference: int | None,
    ) -> list[dict]:
        try:
            self.supabase.table("demo_jobs").update({"status": "planning"}).eq("id", job_id).execute()

            system_prompt = (
                "You are a product demo planner. Given a product URL and user prompt, "
                "return a structured JSON array of demo steps. Each step must have: "
                "step_order (int), action_type (one of: navigate, click, type, scroll, wait, highlight), "
                "instruction (clear natural language description of the action). "
                "Return ONLY valid JSON, no explanation, no markdown. "
                "Keep steps concise. Aim for 8-12 steps maximum."
            )

            user_parts = [f"Product URL: {product_url}", f"Prompt: {prompt}"]
            if goal:
                user_parts.append(f"Goal: {goal}")
            if audience:
                user_parts.append(f"Audience: {audience}")
            if duration_preference is not None:
                user_parts.append(f"Duration preference: {duration_preference} minutes")
            user_message = "\n".join(user_parts)

            response = self.client.messages.create(
                model="claude-opus-4-5",
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": user_message}],
            )

            raw = response.content[0].text

            # Strip markdown code blocks if Claude wraps the response
            raw = raw.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            raw = raw.strip()

            steps = json.loads(raw)

            rows = [
                {
                    "demo_job_id": job_id,
                    "step_order": step["step_order"],
                    "action_type": step["action_type"],
                    "instruction": step["instruction"],
                    "status": "pending",
                }
                for step in steps
            ]
            inserted = self.supabase.table("demo_steps").insert(rows).execute()

            self.supabase.table("demo_jobs").update({"status": "pending"}).eq("id", job_id).execute()

            return inserted.data

        except HTTPException:
            raise
        except Exception as e:
            self.supabase.table("demo_jobs").update({"status": "failed", "error_message": str(e)}).eq("id", job_id).execute()
            raise HTTPException(status_code=500, detail=f"AI planning failed: {e}")
