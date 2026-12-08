from fastapi import FastAPI, Header, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from .config import get_settings
from .models import BatchRequest, Batch, Job
from .comfyui import generate_image, ComfyUIError

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0")
batches: dict[str, Batch] = {}
jobs: dict[str, Job] = {}

app.mount("/dashboard", StaticFiles(directory="app/static", html=True), name="dashboard")

def authorize(x_api_key: str | None):
    if not x_api_key or x_api_key != settings.pixel_factory_api_key or settings.pixel_factory_api_key == "change-me":
        raise HTTPException(status_code=401, detail="Invalid or unconfigured API key.")

async def run_job(job_id: str):
    job = jobs[job_id]
    job.status = "running"
    try:
        job.output_url = await generate_image(job.prompt, job.width, job.height, job.format)
        job.status = "completed"
    except ComfyUIError as exc:
        job.status = "awaiting_gpu" if "not configured" in str(exc) or "Workflow file not found" in str(exc) else "failed"
        job.error = str(exc)
    except Exception as exc:
        job.status = "failed"
        job.error = str(exc)[:500]

@app.get("/")
def dashboard():
    return FileResponse("app/static/index.html")

@app.get("/health")
def health():
    return {"ok": True, "service": settings.app_name, "gpu_configured": bool(settings.comfyui_base_url)}

@app.post("/api/batches", status_code=202)
async def create_batch(payload: BatchRequest, background: BackgroundTasks, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    total = len(payload.prompts) * payload.count_per_prompt
    if total > settings.max_batch_images:
        raise HTTPException(status_code=400, detail=f"Configured limit is {settings.max_batch_images} images per batch.")
    batch = Batch()
    for prompt in payload.prompts:
        for _ in range(payload.count_per_prompt):
            job = Job(batch_id=batch.id, prompt=prompt, width=payload.width, height=payload.height, format=payload.format)
            jobs[job.id] = job
            batch.jobs.append(job)
            background.add_task(run_job, job.id)
    batches[batch.id] = batch
    return {"batch_id": batch.id, "total_images": total, "status": "accepted", "jobs": batch.jobs}

@app.get("/api/batches/{batch_id}")
def get_batch(batch_id: str, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    batch = batches.get(batch_id)
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found.")
    return batch

@app.get("/api/jobs/{job_id}")
def get_job(job_id: str, x_api_key: str | None = Header(default=None)):
    authorize(x_api_key)
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job

@app.get("/outputs/{key:path}")
def get_output(key: str):
    path = Path(settings.output_dir) / key
    if not path.is_file() or not path.resolve().is_relative_to(Path(settings.output_dir).resolve()):
        raise HTTPException(status_code=404, detail="Output not found.")
    return FileResponse(path)
