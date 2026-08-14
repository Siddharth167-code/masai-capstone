Support Assistant — Module 3 baseline

Setup
- Place the exact 8 policy documents into `support_assistant/docs/doc_01.txt` through `doc_08.txt` (replace placeholders). Do NOT modify policy facts.
- Install dependencies (recommended in a venv):

```bash
python -m pip install -r support_assistant/requirements.txt
```

Run
- Start the API (development):

```bash
python -m support_assistant.main
# or
uvicorn support_assistant.main:app --reload
```

API
- POST `/ask` with JSON body `{ "query": "..." }`.
- Response model: `answer` (str), `sources` (list of chunk ids), `confidence` (float).

Ingesting documents via API
- You can POST the 8 policy documents to `/ingest` as JSON with keys `doc_01`..`doc_08` containing the exact document text. Example using `curl`:

```bash
curl -X POST http://localhost:8000/ingest -H 'Content-Type: application/json' \
  -d '{"doc_01":"<full text>", "doc_02":"<full text>", "doc_03":"...", "doc_04":"...", "doc_05":"...", "doc_06":"...", "doc_07":"...", "doc_08":"..."}'
```

After successful ingestion, the server will index chunks and you will get contextual answers for policy queries.

Examples
- Policy question: `{"query": "What is the delivery fee?"}` → returns answer based on retrieved policy context and `sources` containing chunk ids.
- General question: `{"query": "What is the capital of India?"}` → returns `I can only answer questions about Zepto policies right now.`

Architecture
- Ingestion: `support_assistant/rag_pipeline.py::RAGPipeline.ingest_docs` reads and chunks `docs/` files.
- Embedding: `RAGPipeline` uses `sentence-transformers` (`all-MiniLM-L6-v2`) to compute embeddings.
- Retrieval: ChromaDB collection `policies` stores chunks and embeddings; `RAGPipeline.retrieve` performs cosine-similarity retrieval.
- Generation (mock): `retrieve_and_answer` and `direct_answer` in `RAGPipeline` provide mocked answers when `mock_llm=True` (default). In non-mock mode the code leaves placeholders for LLM integration.

Files / Nodes
- `rag_pipeline.py` — ingestion, embedding, retrieval, StateGraph nodes `classify_intent`, `retrieve_and_answer`, `direct_answer`.
- `main.py` — FastAPI server, `/ask` endpoint.
- `docs/` — eight policy documents (replace placeholders with exact texts).

Notes about MOCK_LLM
- Default mode is mock (no API keys needed). In mock mode:
  - `classify_intent` uses a keyword heuristic to classify into `policy_question` or `general_question`.
  - `retrieve_and_answer` returns: `Based on the retrieved context: {top_chunk_snippet}` and `confidence=1.0` with `sources` set to retrieved chunk ids.
  - `direct_answer` returns: `I can only answer questions about Zepto policies right now.`
