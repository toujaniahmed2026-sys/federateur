"""Recall@10 (page de preuve) puis Ragas faithfulness / answer relevancy."""
import asyncio, json
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from backend.app.rag import Rag

async def main():
    rag = Rag(); docs = {r["doc"] for r in rag.rows}
    gold = [g for g in map(json.loads, open("data/golden.jsonl")) if g["doc_name"] in docs]
    hits, rows = 0, []
    for g in gold:
        src = await rag.search(g["question"], g["doc_name"], k=10)
        pages = {e["evidence_page_num"] for e in g["evidence"]}
        hits += bool(pages & {s["page"] for s in src})
        answer = "".join([t async for t in rag.generate(g["question"], src[:5])])
        rows.append({"question": g["question"], "answer": answer, "ground_truth": g["answer"],
                     "contexts": [s["text"] for s in src[:5]]})
    print(f"Recall@10 = {hits/len(gold):.2f} sur {len(gold)} questions")
    print(evaluate(Dataset.from_list(rows), metrics=[faithfulness, answer_relevancy]))

asyncio.run(main())
