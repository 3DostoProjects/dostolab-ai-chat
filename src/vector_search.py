# DostoLab AI Chat: busca semântica
# Dostoiewsky Carvalho | DostoLab Tecnologia LTDA | https://dostolab.com.br
# Licença: veja o arquivo LICENSE

from __future__ import annotations

from dataclasses import dataclass
from math import sqrt

from src.openai_service import create_embeddings


@dataclass
class RetrievalResult:
    hits: list[dict]


def _cosine_similarity(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    norm_a = sqrt(sum(x * x for x in a))
    norm_b = sqrt(sum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def build_index_if_needed(
    api_key: str,
    embedding_model: str,
    chunks: list[dict],
    current_signature: str | None,
    indexed_signature: str | None,
    current_index: list[dict],
) -> list[dict]:
    """Evita recalcular embeddings quando os arquivos não mudaram."""
    if not chunks:
        return []
    if current_signature and current_signature == indexed_signature and current_index:
        return current_index

    texts = [chunk["text"] for chunk in chunks]
    embeddings = create_embeddings(api_key, embedding_model, texts)

    index: list[dict] = []
    for chunk, embedding in zip(chunks, embeddings):
        item = dict(chunk)
        item["embedding"] = embedding
        index.append(item)
    return index


def retrieve_relevant_chunks(
    api_key: str,
    embedding_model: str,
    query: str,
    index: list[dict],
    top_k: int = 4,
) -> RetrievalResult:
    if not query.strip() or not index:
        return RetrievalResult(hits=[])

    query_embedding = create_embeddings(api_key, embedding_model, [query])[0]
    scored: list[dict] = []
    for item in index:
        score = _cosine_similarity(query_embedding, item["embedding"])
        scored_item = {k: v for k, v in item.items() if k != "embedding"}
        scored_item["score"] = score
        scored.append(scored_item)

    scored.sort(key=lambda x: x["score"], reverse=True)
    return RetrievalResult(hits=[item for item in scored[:top_k] if item["score"] > 0.15])
