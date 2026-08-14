from support_assistant.main import app, startup_event
import os

# initialize app state
startup_event()
base = os.path.dirname(__file__)
docs_dir = os.path.join(base, 'docs')
os.makedirs(docs_dir, exist_ok=True)
# write sample docs (test-only)
for i in range(1,9):
    with open(os.path.join(docs_dir, f'doc_{i:02d}.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"This is test policy document {i}. It mentions delivery fee and refund policy.\n")
# ingest
try:
    app.state.pipeline.ingest_docs(docs_dir)
    print('ingested')
except Exception as e:
    print('ingest failed', e)
# run queries
print(app.state.graph.run('What is the delivery fee?').model_dump())
print(app.state.graph.run('What is the capital of India?').model_dump())
