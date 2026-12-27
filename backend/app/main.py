import json, time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sse_starlette.sse import EventSourceResponse
from . import config as c

class Base(DeclarativeBase): pass
class Query(Base):
    __tablename__ = "queries"
    id: Mapped[int] = mapped_column(primary_key=True)
    question: Mapped[str]
    answer: Mapped[str]
    sources: Mapped[str]
    latency_ms: Mapped[int]

class Ask(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    question: str = Field(min_length=3, max_length=500)
    doc: str | None = None

engine = create_async_engine(c.DB)
Session = async_sessionmaker(engine, expire_on_commit=False)

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    if not hasattr(app.state, "rag"):
        from .rag import Rag
        app.state.rag = Rag()
    yield

app = FastAPI(title="FinSight", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:3000"], allow_methods=["*"], allow_headers=["*"])

@app.get("/health")
async def health(): return {"status": "ok"}

@app.get("/api/v1/history")
async def history(limit: int = 10, offset: int = 0):
    async with Session() as s:
        rows = (await s.scalars(select(Query).order_by(Query.id.desc()).limit(limit).offset(offset))).all()
    return [{"question": r.question, "answer": r.answer,
             "sources": json.loads(r.sources or "[]"), "latency_ms": r.latency_ms} for r in rows]

@app.post("/api/v1/chat/stream")
async def chat(body: Ask, request: Request):
    async def events():
        start, answer = time.perf_counter(), ""
        def msg(**d): return {"data": json.dumps(d)}
        try:
            yield msg(type="status", message="Recherche hybride…")
            sources = await request.app.state.rag.search(body.question, body.doc)
            yield msg(type="sources", citations=sources)
            async for t in request.app.state.rag.generate(body.question, sources):
                answer += t
                yield msg(type="token", content=t)
            ms = int((time.perf_counter()-start)*1000)
            async with Session.begin() as s:
                s.add(Query(question=body.question, answer=answer, sources=json.dumps([(x["doc"], x["page"]) for x in sources]), latency_ms=ms))
            yield msg(type="done", latency_ms=ms)
        except Exception as e:
            yield msg(type="error", message=f"Échec : {type(e).__name__}")
    return EventSourceResponse(events())
