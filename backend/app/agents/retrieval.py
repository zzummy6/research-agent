import json
from typing import Optional
from app.agents.base import AgentBase
from app.tools.web_scraper import fetch_webpage, CleanPage
from app.tools.vector_store import build_vector_index, chunk_text, DocumentChunk
from app.tools.retrieval import retrieve_evidence, Evidence


TOOLS_DEFINITION = [
    {
        "type": "function",
        "function": {
            "name": "fetch_webpage",
            "description": "Fetch and extract clean content from a webpage URL. Returns title, main content, author, and publish date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "url": {
                        "type": "string",
                        "description": "The URL to fetch"
                    },
                    "timeout": {
                        "type": "integer",
                        "description": "Timeout in seconds (default: 30)"
                    }
                },
                "required": ["url"]
            }
        }
    }
]


class RetrievalAgent(AgentBase):
    def __init__(self, task_id: int, **kwargs):
        super().__init__(
            name="RetrievalAgent",
            role="信息检索与向量存储专家",
            goal="抓取网页内容，进行分块和向量化，存入向量数据库",
            tools=TOOLS_DEFINITION,
            **kwargs
        )
        self.task_id = task_id

    def fetch_and_index(self, url: str) -> Optional[CleanPage]:
        self.log(f"Fetching: {url}")

        try:
            page = fetch_webpage(url)
            if page and page.content:
                self.log(f"Fetched: {page.title} ({len(page.content)} chars)")
                return page
            else:
                self.log(f"Failed to fetch or empty content: {url}")
                return None
        except Exception as e:
            self.log(f"Error fetching {url}: {e}")
            return None

    def index_page(self, page: CleanPage, chunk_size: int = 500) -> int:
        text = page.content
        if not text or len(text) < 50:
            return 0

        chunks = chunk_text(text, chunk_size=chunk_size)

        doc_chunks = [
            DocumentChunk(
                text=chunk,
                metadata={
                    "url": page.url,
                    "title": page.title,
                    "author": page.author,
                    "publish_date": page.publish_date
                }
            )
            for chunk in chunks
        ]

        if doc_chunks:
            result = build_vector_index(self.task_id, doc_chunks)
            self.log(f"Indexed {result.chunk_count} chunks")
            return result.chunk_count

        return 0

    def fetch_and_index_batch(self, urls: list[str]) -> dict[str, int]:
        results = {}

        for url in urls:
            page = self.fetch_and_index(url)
            if page:
                chunk_count = self.index_page(page)
                results[url] = chunk_count
            else:
                results[url] = 0

        return results

    def retrieve(self, query: str, chapter: str = "", top_k: int = 5) -> list[Evidence]:
        return retrieve_evidence(query, self.task_id, chapter=chapter, top_k=top_k)
