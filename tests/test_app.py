import json
from fastapi.testclient import TestClient
from backend.app.core import chunk, rrf
from backend.app.main import app

class Fake:
    async def search(self, q, doc=None, k=5): return [{"doc": "A_2022", "page": 0, "score": .9, "text": "x"}]
    async def generate(self, q, s):
        for t in ["Bon", "jour"]: yield t

def test_rrf(): assert rrf([1, 2, 3], [2, 4])[0] == 2
def test_chunk(): assert len(chunk("a"*3000)) == 3 and chunk("") == []

def test_stream():
    app.state.rag = Fake()
    with TestClient(app) as c:
        r = c.post("/api/v1/chat/stream", json={"question": "Revenue?"})
        events = [json.loads(l[6:]) for l in r.text.splitlines() if l.startswith("data: ")]
        assert [e["type"] for e in events] == ["status", "sources", "token", "token", "done"]
        assert c.post("/api/v1/chat/stream", json={"question": ""}).status_code == 422
