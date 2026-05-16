import os
import json
import numpy as np
import faiss
from typing import Optional, List
from sentence_transformers import SentenceTransformer
from app.config import settings
from app.schemas.schemas import DocumentChunk, VectorIndexResult


class VectorStore:
    def __init__(self, task_id: int):
        self.task_id = task_id
        self.index_path = f"data/faiss_index/task_{task_id}"
        self.meta_path = f"data/faiss_index/task_{task_id}_meta.json"
        os.makedirs(self.index_path, exist_ok=True)
        self.model = SentenceTransformer(settings.embedding_model, device=settings.embedding_device)
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index: Optional[faiss.Index] = None
        self.metadata: List[dict] = []
        self._load()

    def _load(self):
        if os.path.exists(self.index_path + "/index.faiss"):
            self.index = faiss.read_index(self.index_path + "/index.faiss")
            if os.path.exists(self.meta_path):
                with open(self.meta_path, "r", encoding="utf-8") as f:
                    self.metadata = json.load(f)
        else:
            self.index = faiss.IndexFlatL2(self.dimension)
            self.metadata = []

    def _save(self):
        faiss.write_index(self.index, self.index_path + "/index.faiss")
        with open(self.meta_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, ensure_ascii=False)

    def add_chunks(self, chunks: List[DocumentChunk]) -> VectorIndexResult:
        if not chunks:
            return VectorIndexResult(index_id=str(self.task_id), chunk_count=0)

        texts = [chunk.text for chunk in chunks]
        embeddings = self.model.encode(texts, convert_to_numpy=True)

        vectors = embeddings.astype('float32')
        if vectors.ndim == 1:
            vectors = vectors.reshape(-1, 1)

        self.index.add(vectors)

        for chunk in chunks:
            self.metadata.append({
                "text": chunk.text[:500],
                "metadata": chunk.metadata
            })

        self._save()

        return VectorIndexResult(
            index_id=str(self.task_id),
            chunk_count=len(chunks)
        )

    def search(self, query: str, top_k: int = 5) -> List[tuple]:
        query_vector = self.model.encode([query], convert_to_numpy=True)[0].astype('float32')

        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)

        distances, indices = self.index.search(query_vector, min(top_k, len(self.metadata)))

        results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx < len(self.metadata):
                results.append((idx, float(dist), self.metadata[idx]["text"]))

        return results

    def save(self):
        self._save()


def get_vector_store(task_id: int) -> VectorStore:
    """Get or create a VectorStore for a given task."""
    return VectorStore(task_id)


def build_vector_index(task_id: int, docs: List[DocumentChunk]) -> VectorIndexResult:
    store = VectorStore(task_id)
    return store.add_chunks(docs)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    text_len = len(text)

    while start < text_len:
        end = start + chunk_size
        if end >= text_len:
            chunks.append(text[start:])
            break
        chunks.append(text[start:end])
        start = end - overlap

    return chunks
