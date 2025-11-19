from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, Dict, Any
import uuid
import time
import asyncio
from agents import create_consultation_crew, create_moderator_crew

app = FastAPI(title="Shell Scenario CrewAI Service")

# In-memory job store for demo purposes
jobs_db = {}

class JobRequest(BaseModel):
    scenario_id: str
    job_type: str # "chat" | "consultation" | "synthesis"
    parameters: Dict[str, Any]

async def process_job(job_id: str, job_type: str, params: Dict[str, Any]):
    """Process a job using CrewAI agents."""
    try:
        result = {}

        if job_type == "chat":
            message = params.get("message", "")
            context = params.get("context", "")

            # Use Dr. Wells moderator crew
            crew = create_moderator_crew(message, context)
            crew_result = crew.kickoff()

            result = {"response": str(crew_result)}

        elif job_type == "consultation":
            specialist = params.get("specialist", "economist")
            question = params.get("question", "")

            # Use specialist consultation crew
            crew = create_consultation_crew(specialist, question)
            crew_result = crew.kickoff()

            result = {
                "specialist": specialist,
                "analysis": str(crew_result)
            }

        jobs_db[job_id]["status"] = "completed"
        jobs_db[job_id]["result"] = result

    except Exception as e:
        jobs_db[job_id]["status"] = "failed"
        jobs_db[job_id]["error"] = str(e)

@app.get("/")
def read_root():
    return {"status": "healthy", "service": "crewai-agent-service"}

@app.post("/jobs")
async def create_job(job: JobRequest, background_tasks: BackgroundTasks):
    job_id = str(uuid.uuid4())
    jobs_db[job_id] = {
        "id": job_id,
        "scenario_id": job.scenario_id,
        "type": job.job_type,
        "status": "queued",
        "created_at": time.time()
    }
    
    background_tasks.add_task(process_job, job_id, job.job_type, job.parameters)
    
    return {"job_id": job_id, "status": "queued"}

@app.get("/jobs/{job_id}")
def get_job_status(job_id: str):
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")
    return jobs_db[job_id]
