import asyncio
import json
import uuid
from datetime import datetime
from typing import Optional, AsyncGenerator
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.models import ResearchTask, ReportSection, SourcePage
from app.schemas.schemas import (
    ResearchStartRequest,
    TaskStatusResponse,
    SectionResponse,
    SourceResponse,
    StreamEvent
)
from app.services.research import ResearchWorkflow
from app.tools.exporter import export_report, generate_markdown_report


router = APIRouter(prefix="/api/research", tags=["research"])

workflows: dict[str, tuple[int, ResearchWorkflow]] = {}


async def event_generator(task_id: int, workflow: ResearchWorkflow) -> AsyncGenerator[str, None]:
    while True:
        try:
            event = await asyncio.wait_for(workflow._event_queue.get(), timeout=60.0)
            yield f"data: {json.dumps(event, ensure_ascii=False)}\n\n"
        except asyncio.TimeoutError:
            yield f"data: {json.dumps({'event': 'ping', 'data': {}}, ensure_ascii=False)}\n\n"


@router.post("/start")
async def start_research(
    request: ResearchStartRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db)
):
    task = ResearchTask(
        topic=request.topic,
        status="pending"
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)

    workflow = ResearchWorkflow(task_id=task.id, db=db)

    stream_id = str(uuid.uuid4())
    workflows[stream_id] = (task.id, workflow)

    background_tasks.add_task(workflow.run, request.topic, request.requirements)

    return {
        "task_id": task.id,
        "stream_id": stream_id,
        "topic": task.topic,
        "status": "started"
    }


@router.get("/{task_id}")
async def get_task_status(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    return TaskStatusResponse(
        id=task.id,
        topic=task.topic,
        status=task.status,
        created_at=task.created_at,
        updated_at=task.updated_at
    )


@router.get("/{task_id}/stream")
async def stream_research_events(
    task_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    workflow = ResearchWorkflow(task_id=task.id, db=db)

    for stream_id, (tid, wf) in list(workflows.items()):
        if tid == task_id:
            workflow = wf
            break

    return StreamingResponse(
        event_generator(task_id, workflow),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.get("/{task_id}/sections")
async def get_sections(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ReportSection)
        .where(ReportSection.task_id == task_id)
        .order_by(ReportSection.order_index)
    )
    sections = result.scalars().all()

    return [
        SectionResponse(
            id=s.id,
            title=s.title,
            content=s.content,
            order_index=s.order_index,
            status=s.status,
            sources=s.sources or []
        )
        for s in sections
    ]


@router.post("/{task_id}/rerun-section")
async def rerun_section(
    task_id: int,
    section_id: int,
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    workflow = ResearchWorkflow(task_id=task.id, db=db)

    try:
        result_data = await workflow.rerun_section(section_id)
        return result_data
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{task_id}/sources")
async def get_sources(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SourcePage)
        .where(SourcePage.task_id == task_id)
        .order_by(SourcePage.created_at.desc())
    )
    sources = result.scalars().all()

    return [
        SourceResponse(
            id=s.id,
            url=s.url,
            title=s.title,
            created_at=s.created_at
        )
        for s in sources
    ]


@router.get("/{task_id}/export")
async def export(
    task_id: int,
    format: str = "markdown",
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    result = await db.execute(
        select(ReportSection)
        .where(ReportSection.task_id == task_id)
        .order_by(ReportSection.order_index)
    )
    sections = result.scalars().all()

    sections_data = [
        {"title": s.title, "content": s.content, "sources": s.sources or []}
        for s in sections
    ]

    markdown_text = generate_markdown_report(sections_data, task.topic)

    export_result = export_report(
        markdown_text=markdown_text,
        title=task.topic,
        task_id=task_id,
        format=format
    )

    return {
        "file_path": export_result.file_path,
        "format": export_result.format,
        "topic": task.topic
    }


@router.get("/{task_id}/full-report")
async def get_full_report(task_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ResearchTask).where(ResearchTask.id == task_id))
    task = result.scalar_one_or_none()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    result = await db.execute(
        select(ReportSection)
        .where(ReportSection.task_id == task_id)
        .order_by(ReportSection.order_index)
    )
    sections = result.scalars().all()

    return {
        "task_id": task.id,
        "topic": task.topic,
        "status": task.status,
        "sections": [
            {
                "id": s.id,
                "title": s.title,
                "content": s.content,
                "status": s.status,
                "sources": s.sources or []
            }
            for s in sections
        ]
    }
