import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db, AsyncSessionLocal
from app.routers.research import router as research_router
from app.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    os.makedirs("data/faiss_index", exist_ok=True)
    os.makedirs("data/exports", exist_ok=True)

    async with AsyncSessionLocal() as session:
        await init_db()

    yield


app = FastAPI(
    title="Research Report Agent API",
    description="基于多智能体协作的自动化行业研报生成系统",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(research_router)


@app.get("/")
async def root():
    return {
        "name": "Research Report Agent API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "start_research": "POST /api/research/start",
            "get_status": "GET /api/research/{task_id}",
            "stream_events": "GET /api/research/{task_id}/stream",
            "get_sections": "GET /api/research/{task_id}/sections",
            "rerun_section": "POST /api/research/{task_id}/rerun-section",
            "get_sources": "GET /api/research/{task_id}/sources",
            "export": "GET /api/research/{task_id}/export"
        }
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=True
    )
