# Company Documents MCP Server

Der Server durchsucht interne FAQ-Dokumente in Chroma und gibt ausschließlich die
passende Antwort über Streamable HTTP zurück.

## Lokal starten

1. Chroma starten: `docker compose up -d`
2. `.env.example` nach `.env` kopieren sowie `OPENAI_API_KEY` und einen langen
   zufälligen `MCP_AUTH_TOKEN` setzen.
3. FAQ-Daten einspielen: `uv run ingest-documents`
4. MCP-Server starten: `uv run mcp-server`

Chroma ist in der lokalen Compose-Konfiguration unter `127.0.0.1:8001` erreichbar.
`CHROMA_HOST` und `CHROMA_PORT` können diese Vorgabe überschreiben.

Der MCP-Endpunkt ist standardmäßig `http://127.0.0.1:8000/mcp`.
`MCP_HOST` und `MCP_PORT` können diese Vorgabe überschreiben. Der Endpunkt verlangt
einen Bearer-Token. Nach dem Serverstart kannst du ihn in einem zweiten Terminal
so aufrufen:

```bash
set -a; source .env; set +a
uv run fastmcp call http://127.0.0.1:8000/mcp search_company_document \\
  --auth "$MCP_AUTH_TOKEN" query="Wie beantrage ich Urlaub?"
```

Die Collection verwendet `text-embedding-3-small` und akzeptiert nur Treffer mit
einer Cosine-Distanz von höchstens `0.5`.
