import os
QDRANT=os.getenv("QDRANT_URL","http://localhost:6333")
DB=os.getenv("DATABASE_URL","sqlite+aiosqlite:///history.db")
EMBED=os.getenv("EMBED_MODEL","BAAI/bge-m3")
RERANK=os.getenv("RERANK_MODEL","BAAI/bge-reranker-base")
LLM=os.getenv("LLM_MODEL","gpt-4o-mini")
CHUNKS="data/chunks.jsonl"
COLL="filings"
