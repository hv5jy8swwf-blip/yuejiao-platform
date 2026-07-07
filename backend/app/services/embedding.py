import requests
from typing import List
from app.core.config import settings

EMBEDDING_URL = "https://dashscope.aliyuncs.com/api/v1/services/embeddings/text-embedding/text-embedding"
EMBEDDING_MODEL = "text-embedding-v3"
BATCH_SIZE = 10


def embed_texts(texts: List[str]) -> List[List[float]]:
    all_embeddings = []
    for i in range(0, len(texts), BATCH_SIZE):
        batch = texts[i:i + BATCH_SIZE]
        cleaned = [t.strip() for t in batch if t and t.strip()]
        if not cleaned:
            continue
        resp = requests.post(
            EMBEDDING_URL,
            headers={
                "Authorization": f"Bearer {settings.LLM_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "model": EMBEDDING_MODEL,
                "input": {"texts": cleaned},
            },
            timeout=60,
        )
        try:
            resp.raise_for_status()
        except Exception:
            raise RuntimeError(f"Embedding API error ({resp.status_code}): {resp.text[:300]}")
        data = resp.json()
        embeddings = [item["embedding"] for item in data["output"]["embeddings"]]
        all_embeddings.extend(embeddings)
    return all_embeddings


def embed_query(text: str) -> List[float]:
    return embed_texts([text])[0]
