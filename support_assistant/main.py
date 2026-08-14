from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
import uvicorn
from .rag_pipeline import initialize_from_docs, StateGraph, ResponseModel
import os
from fastapi import Body
from typing import List


app = FastAPI(title="Support Assistant (Mock LLM)")


class QueryIn(BaseModel):
    query: str


@app.on_event("startup")
def startup_event():
    base = os.path.dirname(__file__)
    # initialize pipeline and graph
    app.state.pipeline = initialize_from_docs(base)
    app.state.graph = StateGraph(app.state.pipeline)


@app.post('/ask', response_model=ResponseModel)
def ask(q: QueryIn):
    try:
        resp = app.state.graph.run(q.query)
        return resp
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post('/ingest')
def ingest(docs: Dict[str, str] = Body(...)):
    """Ingest documents into support_assistant/docs/ and trigger embedding ingestion.

    Provide a JSON object with keys 'doc_01'..'doc_08' and their text values.
    """
    base = os.path.dirname(__file__)
    docs_dir = os.path.join(base, 'docs')
    os.makedirs(docs_dir, exist_ok=True)
    # expect keys doc_01 .. doc_08
    for i in range(1, 9):
        key = f'doc_{i:02d}'
        if key not in docs:
            raise HTTPException(status_code=400, detail=f'Missing key: {key}')
        path = os.path.join(docs_dir, f'doc_{i:02d}.txt')
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(docs[key])
    # reinitialize ingestion
    try:
        app.state.pipeline.ingest_docs(docs_dir)
    except RuntimeError as e:
        raise HTTPException(status_code=400, detail=str(e))
    return {"status": "ingested", "files": list(docs.keys())}


if __name__ == '__main__':
    uvicorn.run('support_assistant.main:app', host='0.0.0.0', port=8000, reload=False)
