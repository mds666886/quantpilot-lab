from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .db import get_research_task, init_db, list_research_tasks
from .llm.provider_factory import get_provider_status
from .models.schemas import ProviderStatus, ResearchRequest, ResearchResult
from .services.research_workflow import run_research

app = FastAPI(title="QuantPilot Lab API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/provider", response_model=ProviderStatus)
def provider_status() -> ProviderStatus:
    return get_provider_status()


@app.post("/api/research", response_model=ResearchResult)
async def create_research(request: ResearchRequest) -> ResearchResult:
    return await run_research(request)


@app.get("/api/research")
def research_list() -> list[dict[str, str]]:
    return list_research_tasks()


@app.get("/api/research/{research_id}")
def research_detail(research_id: str) -> dict:
    result = get_research_task(research_id)
    if not result:
        raise HTTPException(status_code=404, detail="Research task not found")
    return result


@app.get("/api/research/{research_id}/trace")
def research_trace(research_id: str) -> dict:
    result = get_research_task(research_id)
    if not result:
        raise HTTPException(status_code=404, detail="Research task not found")
    return {"id": research_id, "trace": result["trace"]}

