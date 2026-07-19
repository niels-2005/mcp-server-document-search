"""Storage and retrieval helpers for company FAQ documents."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from numbers import Real
from pathlib import Path
from typing import Any, cast

import chromadb
from chromadb.errors import NotFoundError
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
from dotenv import load_dotenv

COLLECTION_NAME = "company_documents"
EMBEDDING_MODEL = "text-embedding-3-small"
MAX_COSINE_DISTANCE = 0.5
MAX_QUERY_LENGTH = 1_000
NO_MATCH_MESSAGE = "Keine passende Antwort gefunden."
DOCUMENTS_PATH = Path(__file__).resolve().parents[2] / "documents" / "company_docs.json"


class DocumentValidationError(ValueError):
    """Raised when the source document file does not have the expected shape."""


@dataclass(frozen=True)
class CompanyDocument:
    id: str
    question: str
    answer: str


@dataclass(frozen=True)
class IngestSummary:
    inserted: int
    updated: int
    deleted: int
    unchanged: int


def load_company_documents(path: Path = DOCUMENTS_PATH) -> list[CompanyDocument]:
    """Read and validate the FAQ source file."""
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise DocumentValidationError(f"Dokumentdatei nicht gefunden: {path}") from exc
    except OSError as exc:
        raise DocumentValidationError(
            f"Dokumentdatei kann nicht gelesen werden: {path}"
        ) from exc
    except json.JSONDecodeError as exc:
        raise DocumentValidationError(f"Ungültiges JSON in {path}: {exc.msg}") from exc

    if not isinstance(payload, list):
        raise DocumentValidationError(
            "Die Dokumentdatei muss ein JSON-Array enthalten."
        )

    documents: list[CompanyDocument] = []
    known_ids: set[str] = set()
    for index, item in enumerate(payload):
        if not isinstance(item, dict):
            raise DocumentValidationError(f"Eintrag {index} muss ein JSON-Objekt sein.")

        document_id = item.get("id")
        question = item.get("question")
        answer = item.get("answer")
        if not (
            isinstance(document_id, str)
            and document_id.strip()
            and isinstance(question, str)
            and question.strip()
            and isinstance(answer, str)
            and answer.strip()
        ):
            raise DocumentValidationError(
                "Eintrag "
                f"{index} benötigt nichtleere String-Felder id, question und answer."
            )
        if document_id in known_ids:
            raise DocumentValidationError(f"Doppelte Dokument-ID: {document_id}")

        known_ids.add(document_id)
        documents.append(
            CompanyDocument(
                id=document_id.strip(),
                question=question.strip(),
                answer=answer.strip(),
            )
        )
    return documents


def get_chroma_client() -> chromadb.ClientAPI:
    """Create an HTTP client for the development or deployment Chroma instance."""
    load_dotenv()
    host = os.getenv("CHROMA_HOST", "127.0.0.1")
    try:
        port = int(os.getenv("CHROMA_PORT", "8001"))
    except ValueError as exc:
        raise RuntimeError("CHROMA_PORT muss eine ganze Zahl sein.") from exc
    return chromadb.HttpClient(host=host, port=port)


def get_embedding_function() -> OpenAIEmbeddingFunction:
    """Create the embedding function used consistently for ingestion and search."""
    load_dotenv()
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY ist nicht gesetzt.")
    return OpenAIEmbeddingFunction(api_key=api_key, model_name=EMBEDDING_MODEL)


def get_or_create_collection(client: chromadb.ClientAPI) -> Any:
    """Return the configured FAQ collection, creating it when it is missing."""
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        # Chroma's generic protocol does not match OpenAIEmbeddingFunction's
        # string-only callable signature in the installed version.
        embedding_function=cast(Any, get_embedding_function()),
        configuration={"hnsw": {"space": "cosine"}},
    )


def sync_documents(
    client: chromadb.ClientAPI, documents: list[CompanyDocument]
) -> IngestSummary:
    """Make the Chroma collection exactly match the provided FAQ records."""
    collection = get_or_create_collection(client)
    existing = collection.get(include=["documents", "metadatas"])
    existing_records = {
        record_id: (question, metadata or {})
        for record_id, question, metadata in zip(
            existing["ids"],
            existing.get("documents") or [],
            existing.get("metadatas") or [],
            strict=True,
        )
    }

    to_upsert: list[CompanyDocument] = []
    inserted = updated = unchanged = 0
    for document in documents:
        stored = existing_records.get(document.id)
        if stored is None:
            inserted += 1
            to_upsert.append(document)
        elif stored != (document.question, {"answer": document.answer}):
            updated += 1
            to_upsert.append(document)
        else:
            unchanged += 1

    if to_upsert:
        collection.upsert(
            ids=[document.id for document in to_upsert],
            documents=[document.question for document in to_upsert],
            metadatas=[{"answer": document.answer} for document in to_upsert],
        )

    source_ids = {document.id for document in documents}
    stale_ids = sorted(set(existing_records) - source_ids)
    if stale_ids:
        collection.delete(ids=stale_ids)

    return IngestSummary(
        inserted=inserted,
        updated=updated,
        deleted=len(stale_ids),
        unchanged=unchanged,
    )


def search_company_documents(
    query: str, client: chromadb.ClientAPI | None = None
) -> str:
    """Return the answer for the nearest question when it satisfies the threshold."""
    normalized_query = query.strip()
    if not normalized_query:
        return NO_MATCH_MESSAGE
    if len(normalized_query) > MAX_QUERY_LENGTH:
        raise ValueError(
            f"Die Suchanfrage darf maximal {MAX_QUERY_LENGTH} Zeichen enthalten."
        )

    client = client or get_chroma_client()
    try:
        collection = client.get_collection(
            name=COLLECTION_NAME,
            embedding_function=cast(Any, get_embedding_function()),
        )
    except NotFoundError:
        return NO_MATCH_MESSAGE

    result = collection.query(
        query_texts=[normalized_query], n_results=1, include=["metadatas", "distances"]
    )
    distances = result.get("distances") or []
    metadatas = result.get("metadatas") or []
    if not distances or not distances[0] or not metadatas or not metadatas[0]:
        return NO_MATCH_MESSAGE

    distance = distances[0][0]
    answer = metadatas[0][0].get("answer")
    if (
        not isinstance(distance, Real)
        or distance > MAX_COSINE_DISTANCE
        or not isinstance(answer, str)
    ):
        return NO_MATCH_MESSAGE
    return answer
