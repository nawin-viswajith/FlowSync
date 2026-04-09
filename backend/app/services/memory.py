from __future__ import annotations

import math
from collections.abc import Iterable

import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from chromadb.config import Settings as ChromaSettings

from ..config import settings


class HashEmbeddingFunction(EmbeddingFunction[Documents]):
    """Small deterministic embedding to keep Chroma local-only and dependency-light."""

    def __call__(self, input: Documents) -> Embeddings:
        vectors: Embeddings = []
        for document in input:
            buckets = [0.0] * 64
            tokens = document.lower().split()
            if not tokens:
                vectors.append(buckets)
                continue

            for token in tokens:
                index = hash(token) % len(buckets)
                buckets[index] += 1.0

            magnitude = math.sqrt(sum(value * value for value in buckets)) or 1.0
            vectors.append([value / magnitude for value in buckets])
        return vectors


class MemoryStore:
    def __init__(self) -> None:
        package_root = (__package__ or 'app.services').rsplit('.', 1)[0]
        telemetry_impl = f'{package_root}.chroma_telemetry.NoOpProductTelemetryClient'
        chroma_settings = ChromaSettings(
            anonymized_telemetry=False,
            chroma_product_telemetry_impl=telemetry_impl,
            chroma_telemetry_impl=telemetry_impl,
        )
        self.client = chromadb.PersistentClient(
            path=str(settings.chroma_dir),
            settings=chroma_settings,
        )
        embedding = HashEmbeddingFunction()
        self.collections = {
            "meal_memory": self.client.get_or_create_collection(
                name="meal_memory",
                embedding_function=embedding,
            ),
            "biometric_memory": self.client.get_or_create_collection(
                name="biometric_memory",
                embedding_function=embedding,
            ),
            "routine_memory": self.client.get_or_create_collection(
                name="routine_memory",
                embedding_function=embedding,
            ),
        }

    def remember(
        self,
        collection_name: str,
        item_id: str,
        document: str,
        metadata: dict[str, str | int | float],
    ) -> None:
        collection = self.collections[collection_name]
        collection.upsert(
            ids=[item_id],
            documents=[document],
            metadatas=[metadata],
        )

    def query(self, collection_name: str, query_text: str, limit: int = 3) -> list[str]:
        collection = self.collections[collection_name]
        result = collection.query(query_texts=[query_text], n_results=limit)
        documents = result.get("documents") or [[]]
        return [doc for doc in documents[0] if doc]

    def multi_query(self, collection_names: Iterable[str], query_text: str, limit: int = 2) -> list[str]:
        names = list(collection_names)
        hits: list[str] = []
        for collection_name in names:
            hits.extend(self.query(collection_name, query_text, limit=limit))
        return hits[: max(limit, 1) * max(len(names), 1)]
