import asyncio, json, math, pathlib
from openai import AsyncOpenAI
from qdrant_client import QdrantClient, models
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from .core import tokens, rrf
from . import config as c

SYSTEM = ("You are a financial analyst. Answer only from the sources, cite them as [1], [2]. "
          "If the sources do not contain the answer, say so. Reply in the user's language.")

class Rag:
    def __init__(self):
        p = pathlib.Path(c.CHUNKS)
        self.rows = [json.loads(l) for l in open(p, encoding="utf-8")] if p.exists() else []
        corpus = [tokens(f"{r['company']} {r['year']} {r['text']}") for r in self.rows]
        self.bm25 = BM25Okapi(corpus) if corpus else None
        self.emb, self.ce = SentenceTransformer(c.EMBED), CrossEncoder(c.RERANK)
        self.q, self.llm = QdrantClient(c.QDRANT), AsyncOpenAI()

    def _search(self, question, doc, k):
        if not self.rows:
            return []
        flt = models.Filter(must=[models.FieldCondition(key="doc", match=models.MatchValue(value=doc))]) if doc else None
        v = self.emb.encode(question, normalize_embeddings=True).tolist()
        dense = [p.id for p in self.q.query_points(c.COLL, query=v, query_filter=flt, limit=20).points]
        s = self.bm25.get_scores(tokens(question))
        ids = [i for i, r in enumerate(self.rows) if not doc or r["doc"] == doc]
        sparse = sorted(ids, key=lambda i: s[i], reverse=True)[:20]
        cand = rrf(dense, sparse)[:20]
        scores = self.ce.predict([(question, self.rows[i]["text"]) for i in cand])
        out, seen = [], set()
        for sc, i in sorted(zip(scores, cand), key=lambda x: -x[0]):
            r = self.rows[i]
            if (r["doc"], r["page"]) not in seen:
                seen.add((r["doc"], r["page"]))
                p = float(sc) if 0 <= sc <= 1 else 1/(1+math.exp(-float(sc)))
                out.append({"doc": r["doc"], "page": r["page"], "score": round(p, 3), "text": r["parent"][:6000]})
        return out[:k]

    async def search(self, question, doc=None, k=5):
        return await asyncio.to_thread(self._search, question, doc, k)

    async def generate(self, question, sources):
        ctx = "\n\n".join(f"[{n}] {s['doc']} page {s['page']+1}\n{s['text']}" for n, s in enumerate(sources, 1))
        stream = await self.llm.chat.completions.create(model=c.LLM, temperature=0, stream=True, messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Sources:\n{ctx}\n\nQuestion: {question}"}])
        async for part in stream:
            if part.choices and part.choices[0].delta.content:
                yield part.choices[0].delta.content
