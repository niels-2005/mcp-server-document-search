from __future__ import annotations

import json

import pytest

from mcp_server import get_http_server_config
from mcp_server.chroma import (
    MAX_QUERY_LENGTH,
    NO_MATCH_MESSAGE,
    CompanyDocument,
    DocumentValidationError,
    get_chroma_client,
    get_embedding_function,
    load_company_documents,
    search_company_documents,
    sync_documents,
)


class FakeCollection:
    def __init__(self) -> None:
        self.records: dict[str, tuple[str, dict[str, str]]] = {}

    def get(self, include: list[str]) -> dict[str, list[object]]:
        return {
            "ids": list(self.records),
            "documents": [record[0] for record in self.records.values()],
            "metadatas": [record[1] for record in self.records.values()],
        }

    def upsert(
        self, *, ids: list[str], documents: list[str], metadatas: list[dict[str, str]]
    ) -> None:
        self.records.update(
            dict(zip(ids, zip(documents, metadatas, strict=True), strict=True))
        )

    def delete(self, *, ids: list[str]) -> None:
        for record_id in ids:
            del self.records[record_id]


def test_load_company_documents_rejects_duplicate_ids(tmp_path) -> None:
    source = tmp_path / "documents.json"
    source.write_text(
        json.dumps(
            [
                {"id": "faq-1", "question": "A", "answer": "B"},
                {"id": "faq-1", "question": "C", "answer": "D"},
            ]
        ),
        encoding="utf-8",
    )

    with pytest.raises(DocumentValidationError, match="Doppelte Dokument-ID"):
        load_company_documents(source)


@pytest.mark.parametrize(
    "record",
    [
        pytest.param({"id": "faq-1", "question": "A"}, id="missing-answer"),
        pytest.param({"id": "faq-1", "question": "A", "answer": ""}, id="empty-answer"),
        pytest.param(
            {"id": "faq-1", "question": "A", "answer": 1}, id="non-string-answer"
        ),
    ],
)
def test_load_company_documents_rejects_invalid_record_fields(tmp_path, record) -> None:
    source = tmp_path / "documents.json"
    source.write_text(json.dumps([record]), encoding="utf-8")

    with pytest.raises(DocumentValidationError, match="nichtleere String-Felder"):
        load_company_documents(source)


def test_sync_documents_upserts_changes_and_deletes_stale(monkeypatch) -> None:
    collection = FakeCollection()
    collection.records = {
        "changed": ("Alte Frage", {"answer": "Alte Antwort"}),
        "stale": ("Veraltet", {"answer": "Veraltet"}),
    }
    monkeypatch.setattr(
        "mcp_server.chroma.get_or_create_collection", lambda _: collection
    )

    summary = sync_documents(
        object(),
        [
            CompanyDocument("new", "Neue Frage", "Neue Antwort"),
            CompanyDocument("changed", "Neue Frage 2", "Neue Antwort 2"),
        ],
    )

    assert summary.inserted == 1
    assert summary.updated == 1
    assert summary.deleted == 1
    assert collection.records == {
        "new": ("Neue Frage", {"answer": "Neue Antwort"}),
        "changed": ("Neue Frage 2", {"answer": "Neue Antwort 2"}),
    }


class QueryCollection:
    def __init__(self, result: dict[str, list[list[object]]]) -> None:
        self.result = result
        self.query_texts: list[str] | None = None

    def query(
        self, *, query_texts: list[str], **kwargs: object
    ) -> dict[str, list[list[object]]]:
        self.query_texts = query_texts
        return self.result


class QueryClient:
    def __init__(self, collection: QueryCollection) -> None:
        self.collection = collection

    def get_collection(self, **kwargs) -> QueryCollection:
        return self.collection


def test_search_returns_only_answer_within_threshold(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.get_embedding_function", lambda: object())
    client = QueryClient(
        QueryCollection(
            {"distances": [[0.5]], "metadatas": [[{"answer": "Die Antwort"}]]}
        )
    )

    assert search_company_documents("Eine Frage", client) == "Die Antwort"


def test_search_returns_no_match_above_threshold(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.get_embedding_function", lambda: object())
    client = QueryClient(
        QueryCollection(
            {"distances": [[0.51]], "metadatas": [[{"answer": "Nicht zeigen"}]]}
        )
    )

    assert search_company_documents("Eine Frage", client) == NO_MATCH_MESSAGE


def test_search_returns_no_match_without_answer_metadata(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.get_embedding_function", lambda: object())
    client = QueryClient(QueryCollection({"distances": [[0.1]], "metadatas": [[{}]]}))

    assert search_company_documents("Eine Frage", client) == NO_MATCH_MESSAGE


def test_search_returns_no_match_for_non_numeric_distance(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.get_embedding_function", lambda: object())
    client = QueryClient(
        QueryCollection(
            {"distances": [["invalid"]], "metadatas": [[{"answer": "Antwort"}]]}
        )
    )

    assert search_company_documents("Eine Frage", client) == NO_MATCH_MESSAGE


def test_search_returns_no_match_for_empty_query() -> None:
    assert search_company_documents("   ") == NO_MATCH_MESSAGE


def test_search_normalizes_query_before_querying(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.get_embedding_function", lambda: object())
    collection = QueryCollection(
        {"distances": [[0.1]], "metadatas": [[{"answer": "Antwort"}]]}
    )
    client = QueryClient(collection)

    search_company_documents("  Eine Frage  ", client)

    assert collection.query_texts == ["Eine Frage"]


def test_search_rejects_query_exceeding_maximum_length() -> None:
    query = "x" * (MAX_QUERY_LENGTH + 1)

    with pytest.raises(ValueError, match=f"maximal {MAX_QUERY_LENGTH}"):
        search_company_documents(query)


def test_load_company_documents_wraps_read_error(tmp_path, monkeypatch) -> None:
    source = tmp_path / "documents.json"

    def raise_permission_error(*args, **kwargs) -> str:
        raise PermissionError("Zugriff verweigert")

    monkeypatch.setattr(type(source), "read_text", raise_permission_error)

    with pytest.raises(
        DocumentValidationError, match="kann nicht gelesen werden"
    ) as exc_info:
        load_company_documents(source)

    assert isinstance(exc_info.value.__cause__, PermissionError)


def test_http_server_config_uses_environment_defaults(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.delenv("MCP_HOST", raising=False)
    monkeypatch.delenv("MCP_PORT", raising=False)

    config = get_http_server_config()

    assert config.host == "127.0.0.1"
    assert config.port == 8000
    assert config.auth_token == "test-token"


def test_http_server_config_requires_auth_token(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.load_dotenv", lambda: False)
    monkeypatch.delenv("MCP_AUTH_TOKEN", raising=False)

    with pytest.raises(RuntimeError, match="MCP_AUTH_TOKEN"):
        get_http_server_config()


def test_http_server_config_rejects_non_integer_port(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.load_dotenv", lambda: False)
    monkeypatch.setenv("MCP_AUTH_TOKEN", "test-token")
    monkeypatch.setenv("MCP_PORT", "invalid")

    with pytest.raises(RuntimeError, match="MCP_PORT"):
        get_http_server_config()


def test_chroma_client_persists_documents_across_client_instances(tmp_path) -> None:
    database_path = tmp_path / "chroma"
    first_client = get_chroma_client(database_path)
    collection = first_client.get_or_create_collection("persistence-test")
    collection.add(ids=["faq-1"], embeddings=[[0.1, 0.2]])

    second_client = get_chroma_client(database_path)
    persisted_collection = second_client.get_collection("persistence-test")

    assert persisted_collection.get(ids=["faq-1"])["ids"] == ["faq-1"]


def test_embedding_function_requires_api_key(monkeypatch) -> None:
    monkeypatch.setattr("mcp_server.chroma.load_dotenv", lambda: False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)

    with pytest.raises(RuntimeError, match="OPENAI_API_KEY"):
        get_embedding_function()
