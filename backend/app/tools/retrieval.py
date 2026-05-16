from typing import List
from app.schemas.schemas import Evidence
from app.tools.vector_store import get_vector_store, VectorStore
from app.config import settings


def retrieve_evidence(query: str, task_id: int, chapter: str = "", top_k: int = 5) -> List[Evidence]:
    try:
        vector_store = get_vector_store(task_id)
    except Exception:
        return []

    if vector_store.index is None or vector_store.index.ntotal == 0:
        return []

    try:
        results = vector_store.search(query, top_k=top_k)
    except Exception:
        return []
