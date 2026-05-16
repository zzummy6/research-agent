import asyncio
import json
from datetime import datetime
from typing import Optional, Callable, AsyncGenerator
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.models import ResearchTask, ReportSection, SourcePage, Chunk
from app.agents.planner import PlannerAgent
from app.agents.search import SearchAgent
from app.agents.retrieval import RetrievalAgent
from app.agents.analyst import AnalystAgent
from app.agents.writer import WriterAgent
from app.agents.reviewer import ReviewerAgent
from app.tools.web_search import SearchResult
from app.tools.exporter import export_report, generate_markdown_report


class ResearchWorkflow:
    def __init__(self, task_id: int, db: AsyncSession):
        self.task_id = task_id
        self.db = db
        self.planner = PlannerAgent(verbose=False)
        self.search_agent = SearchAgent(verbose=False)
        self.retrieval_agent = RetrievalAgent(task_id=task_id, verbose=False)
        self.analyst = AnalystAgent(verbose=False)
        self.writer = WriterAgent(verbose=False)
        self.reviewer = ReviewerAgent(verbose=False)
        self._event_queue: asyncio.Queue = asyncio.Queue()

    async def emit(self, event_type: str, data: dict):
        event = {"event": event_type, "data": data, "timestamp": datetime.now().isoformat()}
        await self._event_queue.put(event)

    async def stream_events(self) -> AsyncGenerator[dict, None]:
        while not self._event_queue.empty():
            yield await self._event_queue.get()

    async def run(self, topic: str, requirements: Optional[str] = None):
        await self.emit("status", {"status": "starting", "message": "开始研究..."})
        await self.emit("progress", {"phase": "planning", "progress": 0, "message": "制定研究计划"})

        task = await self.db.get(ResearchTask, self.task_id)
        if task:
            task.status = "running"
            await self.db.commit()

        try:
            await self._run_planning(topic, requirements)
            await self._run_search_phase()
            await self._run_writing_phase()
            await self._run_review_phase()

            task = await self.db.get(ResearchTask, self.task_id)
            if task:
                task.status = "completed"
                task.updated_at = datetime.utcnow()
                await self.db.commit()

            await self.emit("status", {"status": "completed", "message": "研究完成"})
            await self.emit("progress", {"phase": "completed", "progress": 100, "message": "报告生成完成"})

        except Exception as e:
            await self.emit("error", {"error": str(e), "message": "研究过程出错"})
            task = await self.db.get(ResearchTask, self.task_id)
            if task:
                task.status = "failed"
                await self.db.commit()

    async def _run_planning(self, topic: str, requirements: Optional[str] = None):
        await self.emit("agent", {"agent": "PlannerAgent", "action": "creating_plan", "message": "正在分析主题，制定章节大纲..."})

        plan = self.planner.create_plan(topic, requirements)

        for idx, chapter_outline in enumerate(plan.outline):
            section = ReportSection(
                task_id=self.task_id,
                title=chapter_outline.title,
                content="",
                order_index=idx,
                status="pending",
                sources=[]
            )
            self.db.add(section)

        await self.db.commit()
        await self.emit("plan_created", {
            "outline": [{"title": c.title, "description": c.description, "keywords": c.keywords} for c in plan.outline],
            "search_queries": plan.search_queries
        })
        await self.emit("progress", {"phase": "planning", "progress": 10, "message": f"已创建{len(plan.outline)}个章节"})

    async def _run_search_phase(self):
        await self.emit("progress", {"phase": "searching", "progress": 15, "message": "开始搜索相关信息..."})
        await self.emit("agent", {"agent": "SearchAgent", "action": "searching", "message": "执行批量搜索..."})

        result = await self.db.execute(
            select(ReportSection).where(ReportSection.task_id == self.task_id).order_by(ReportSection.order_index)
        )
        sections = result.scalars().all()

        keywords = []
        for section in sections:
            if hasattr(section, 'title'):
                title_clean = section.title.replace("一、", "").replace("二、", "").replace("三、", "")
                keywords.append(title_clean)
                keywords.append(f"{title_clean} 行业")
                keywords.append(f"{title_clean} 市场")

        keywords = list(set(keywords))[:15]

        all_search_results = {}
        for keyword in keywords:
            await asyncio.sleep(0.1)
            results = self.search_agent.search(keyword, num_results=5)
            all_search_results[keyword] = [
                {"url": r.url, "title": r.title, "snippet": r.snippet}
                for r in results
            ]

        await self.emit("search_complete", {"results_count": sum(len(v) for v in all_search_results.values())})
        await self.emit("progress", {"phase": "searching", "progress": 25, "message": "信息搜索完成"})

        await self._fetch_and_index_sources(all_search_results)

    async def _fetch_and_index_sources(self, search_results: dict):
        await self.emit("agent", {"agent": "RetrievalAgent", "action": "fetching", "message": "抓取并索引网页内容..."})

        urls_to_fetch = []
        for keyword, results in search_results.items():
            for r in results[:3]:
                if r["url"] and "http" in r["url"]:
                    urls_to_fetch.append((r["url"], r["title"], r.get("snippet", "")))

        urls_to_fetch = list({url: (url, title, snippet) for url, title, snippet in urls_to_fetch}.values())

        for idx, (url, title, snippet) in enumerate(urls_to_fetch[:20]):
            await asyncio.sleep(0.2)

            page = self.retrieval_agent.fetch_and_index(url)
            if page and page.content:
                source = SourcePage(
                    task_id=self.task_id,
                    url=url,
                    title=title or page.title,
                    content=page.content
                )
                self.db.add(source)
                await self.db.commit()

                chunk_count = self.retrieval_agent.index_page(page)
                await self.emit("source_indexed", {
                    "url": url,
                    "title": title,
                    "chunk_count": chunk_count
                })

        await self.emit("progress", {"phase": "indexing", "progress": 35, "message": f"已处理{len(urls_to_fetch)}个来源"})

    async def _run_writing_phase(self):
        await self.emit("progress", {"phase": "writing", "progress": 40, "message": "开始撰写报告章节..."})

        result = await self.db.execute(
            select(ReportSection).where(ReportSection.task_id == self.task_id).order_by(ReportSection.order_index)
        )
        sections = result.scalars().all()

        total_sections = len(sections)
        for idx, section in enumerate(sections):
            await self.emit("agent", {"agent": "WriterAgent", "action": "writing", "message": f"正在撰写: {section.title}"})

            section.status = "writing"
            await self.db.commit()

            evidence = self.retrieval_agent.retrieve(
                query=section.title,
                chapter=section.title,
                top_k=5
            )

            analysis = self.analyst.analyze_evidence(
                chapter_title=section.title,
                chapter_desc="",
                evidence_list=evidence
            )

            content = self.writer.write_chapter(
                chapter_title=section.title,
                chapter_desc="",
                evidence_list=evidence,
                analysis=analysis
            )

            section.content = content
            section.status = "completed"
            section.sources = [
                {"url": e.source_url, "title": e.source_title, "snippet": e.content[:200]}
                for e in evidence[:5]
            ]
            section.updated_at = datetime.utcnow()
            await self.db.commit()

            await self.emit("chapter_completed", {
                "section_id": section.id,
                "title": section.title,
                "word_count": len(content)
            })

            progress = 40 + int(((idx + 1) / total_sections) * 30)
            await self.emit("progress", {"phase": "writing", "progress": progress, "message": f"已完成 {idx + 1}/{total_sections} 章节"})

    async def _run_review_phase(self):
        await self.emit("progress", {"phase": "reviewing", "progress": 75, "message": "开始质量审查..."})
        await self.emit("agent", {"agent": "ReviewerAgent", "action": "reviewing", "message": "审查报告质量..."})

        result = await self.db.execute(
            select(ReportSection).where(ReportSection.task_id == self.task_id).order_by(ReportSection.order_index)
        )
        sections = result.scalars().all()

        all_chapters = [{"title": s.title, "content": s.content} for s in sections]

        review_result = self.reviewer.final_review(all_chapters)

        await self.emit("review_completed", {
            "is_approved": review_result.get("is_approved", True),
            "overall_score": review_result.get("overall_score", 7),
            "suggestions": review_result.get("suggestions", []),
            "summary": review_result.get("final_summary", "")
        })

        await self.emit("progress", {"phase": "reviewing", "progress": 85, "message": "质量审查完成"})

    async def rerun_section(self, section_id: int) -> dict:
        result = await self.db.execute(
            select(ReportSection).where(
                ReportSection.id == section_id,
                ReportSection.task_id == self.task_id
            )
        )
        section = result.scalar_one_or_none()

        if not section:
            raise ValueError(f"Section {section_id} not found")

        await self.emit("agent", {"agent": "WriterAgent", "action": "rerunning", "message": f"重新撰写: {section.title}"})

        section.status = "writing"
        await self.db.commit()

        evidence = self.retrieval_agent.retrieve(
            query=section.title,
            chapter=section.title,
            top_k=5
        )

        analysis = self.analyst.analyze_evidence(
            chapter_title=section.title,
            chapter_desc="",
            evidence_list=evidence
        )

        content = self.writer.write_chapter(
            chapter_title=section.title,
            chapter_desc="",
            evidence_list=evidence,
            analysis=analysis
        )

        section.content = content
        section.status = "completed"
        section.sources = [
            {"url": e.source_url, "title": e.source_title, "snippet": e.content[:200]}
            for e in evidence[:5]
        ]
        section.updated_at = datetime.utcnow()
        await self.db.commit()

        await self.emit("section_rerun_completed", {
            "section_id": section.id,
            "title": section.title,
            "word_count": len(content)
        })

        return {
            "section_id": section.id,
            "title": section.title,
            "content": content,
            "sources": section.sources
        }
