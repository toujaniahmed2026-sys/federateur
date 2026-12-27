import json, pathlib, pymupdf
from qdrant_client import QdrantClient, models
from sentence_transformers import SentenceTransformer
from .core import chunk
from . import config as c

def read_pages(folder="data/raw"):
    for pdf in sorted(pathlib.Path(folder).glob("*.pdf")):
        company, year = pdf.stem.split("_")[:2]
        with pymupdf.open(pdf) as d:
            for n, page in enumerate(d):  # pages numérotées à partir de 0, comme FinanceBench
                text = page.get_text(sort=True)
                for part in chunk(text):
                    yield {"doc": pdf.stem, "company": company, "year": year[:4], "page": n,
                           "text": part, "parent": text}

def main():
    rows = list(read_pages())
    pathlib.Path(c.CHUNKS).parent.mkdir(parents=True, exist_ok=True)
    with open(c.CHUNKS, "w", encoding="utf-8") as f:
        f.writelines(json.dumps(r)+"\n" for r in rows)
    model = SentenceTransformer(c.EMBED)
    vec = model.encode([f"{r['company']} {r['year']}\n{r['text']}" for r in rows],
                       batch_size=32, normalize_embeddings=True, show_progress_bar=True)
    q = QdrantClient(c.QDRANT)
    if q.collection_exists(c.COLL): q.delete_collection(c.COLL)
    q.create_collection(c.COLL, vectors_config=models.VectorParams(size=vec.shape[1], distance=models.Distance.COSINE))
    q.upload_collection(c.COLL, vectors=vec, ids=list(range(len(rows))),
                        payload=[{"doc": r["doc"]} for r in rows])
    print(len(rows), "chunks indexés")

if __name__ == "__main__": main()
