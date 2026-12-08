import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import math
import time
import os
import pandas as pd
from typing import List, Dict
from dotenv import load_dotenv
from groq import Groq
from src.config import (
    DATA_PROCESSED_DIR,
    EVAL_DATASET_PATH,
    REPORTS_DIR,
    PipelineConfig,
)
from src.retriever import BilingualHybridRetriever, load_chunks
from src.generator import GroundedGenerator

load_dotenv()


def compute_retrieval_metrics(
    retrieved_ids: List[str], relevant_ids: List[str], k: int = 5
) -> Dict[str, float]:
    """Computes Hit@K, MRR, and NDCG@K for a single query."""
    top_k = retrieved_ids[:k]
    relevant_set = set(relevant_ids)

    # 1. Hit Rate @ K
    hit = 1.0 if any(cid in relevant_set for cid in top_k) else 0.0

    # 2. Mean Reciprocal Rank (MRR)
    mrr = 0.0
    for rank, cid in enumerate(top_k, start=1):
        if cid in relevant_set:
            mrr = 1.0 / rank
            break

    # 3. NDCG @ K
    dcg = 0.0
    for rank, cid in enumerate(top_k, start=1):
        if cid in relevant_set:
            dcg += 1.0 / math.log2(rank + 1)

    ideal_hits = min(len(relevant_set), k)
    idcg = sum(1.0 / math.log2(r + 1) for r in range(1, ideal_hits + 1))
    ndcg = (dcg / idcg) if idcg > 0 else 0.0

    return {"hit_at_k": hit, "mrr": mrr, "ndcg_at_k": ndcg}


class LLMJudge:
    def __init__(self, model_name: str = "openai/gpt-oss-20b"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY missing in .env")
        self.client = Groq(api_key=api_key)
        self.model_name = model_name

    def score_response(
        self, query: str, ground_truth: str, context: str, answer: str
    ) -> Dict:
        judge_prompt = f"""You are an impartial NLP evaluation judge. Score the RAG system's answer on a 1 to 5 scale.

Query: {query}
Ground Truth Reference: {ground_truth}
Retrieved Context:
{context}

Generated Answer:
{answer}

Scoring Rubric:
- faithfulness (1-5): 5 means every claim in the Generated Answer is strictly supported by the Retrieved Context (or it properly refuses when Ground Truth is UNANSWERABLE). 1 means it hallucinates unsupported numbers or facts.
- relevance (1-5): 5 means it directly, accurately, and completely answers the Query compared to the Ground Truth. 1 means it misses the point or fails to refuse an UNANSWERABLE query.

Respond ONLY in valid JSON with keys: "faithfulness" (int), "relevance" (int), "reason" (short 1-sentence string)."""

        try:
            resp = self.client.chat.completions.create(
                model=self.model_name,
                messages=[{"role": "user", "content": judge_prompt}],
                temperature=0.0,
                max_tokens=350,
                response_format={"type": "json_object"},
            )
            return json.loads(resp.choices[0].message.content)
        except Exception as e:
            return {"faithfulness": 0, "relevance": 0, "reason": f"Judge error: {e}"}


def run_benchmark(k: int = 5) -> None:
    cfg = PipelineConfig()
    chunk_file = DATA_PROCESSED_DIR / f"chunks_{cfg.chunk_strategy}_{cfg.chunk_size}.jsonl"
    chunks = load_chunks(chunk_file)

    with open(EVAL_DATASET_PATH, "r", encoding="utf-8") as f:
        eval_items = json.load(f)

    retriever = BilingualHybridRetriever(chunks, cfg)
    generator = GroundedGenerator(model_name="openai/gpt-oss-20b")
    judge = LLMJudge(model_name="openai/gpt-oss-20b")

    modes = ["bm25", "dense", "hybrid_rrf", "hybrid_rerank"]
    ablation_rows = []
    failure_cases = []

    answerable_items = [item for item in eval_items if item["ground_truth"] != "UNANSWERABLE"]

    print(f"\nRunning Retrieval Ablation across {len(answerable_items)} answerable queries (K={k})...")
    for mode in modes:
        hits, mrrs, ndcgs, latencies = [], [], [], []
        for item in answerable_items:
            t0 = time.perf_counter()
            results = retriever.retrieve(item["query"], mode=mode, top_k=k)
            lat_ms = (time.perf_counter() - t0) * 1000

            retrieved_ids = [r.chunk_id for r in results]
            metrics = compute_retrieval_metrics(retrieved_ids, item["relevant_chunk_ids"], k=k)

            hits.append(metrics["hit_at_k"])
            mrrs.append(metrics["mrr"])
            ndcgs.append(metrics["ndcg_at_k"])
            latencies.append(lat_ms)

            if mode == "hybrid_rerank" and metrics["mrr"] < 1.0:
                failure_cases.append({
                    "eval_id": item["eval_id"],
                    "language": item["language"],
                    "query_type": item["query_type"],
                    "query": item["query"],
                    "expected_ids": item["relevant_chunk_ids"],
                    "retrieved_top3": retrieved_ids[:3],
                    "mrr": round(metrics["mrr"], 3),
                })

        ablation_rows.append({
            "Retrieval Pipeline": mode,
            f"Hit@{k}": round(sum(hits) / len(hits), 4),
            "MRR": round(sum(mrrs) / len(mrrs), 4),
            f"NDCG@{k}": round(sum(ndcgs) / len(ndcgs), 4),
            "Avg Latency (ms)": round(sum(latencies) / len(latencies), 2),
        })

    ablation_df = pd.DataFrame(ablation_rows)

    print(f"\nRunning End-to-End Generation & LLM-as-a-Judge across all {len(eval_items)} queries...")
    gen_rows = []
    for item in eval_items:
        top_chunks = retriever.retrieve(item["query"], mode="hybrid_rerank", top_k=3)
        gen_res = generator.generate(item["query"], top_chunks)

        context_str = "\n".join([f"[{c.chunk_id}]: {c.text}" for c in top_chunks])
        scores = judge.score_response(
            query=item["query"],
            ground_truth=item["ground_truth"],
            context=context_str,
            answer=gen_res.answer,
        )

        gen_rows.append({
            "eval_id": item["eval_id"],
            "language": item["language"],
            "query_type": item["query_type"],
            "query": item["query"],
            "ground_truth": item["ground_truth"],
            "generated_answer": gen_res.answer,
            "faithfulness": scores.get("faithfulness", 0),
            "relevance": scores.get("relevance", 0),
            "judge_reason": scores.get("reason", ""),
            "gen_latency_ms": gen_res.latency_ms,
        })
        time.sleep(3.0)  # Gentle pacing for free API rate limits

    gen_df = pd.DataFrame(gen_rows)

    # Save CSV artifacts
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    ablation_csv = REPORTS_DIR / "benchmark_results.csv"
    gen_csv = REPORTS_DIR / "generation_eval.csv"
    ablation_df.to_csv(ablation_csv, index=False, encoding="utf-8-sig")
    gen_df.to_csv(gen_csv, index=False, encoding="utf-8-sig")

    # Build Markdown Research Report
    avg_faith = gen_df["faithfulness"].mean()
    avg_rel = gen_df["relevance"].mean()

    md_lines = [
        "# Bilingual (Bangla-English) Hybrid RAG Benchmark Report\n",
        f"- **Chunking Strategy:** `{cfg.chunk_strategy}` (size={cfg.chunk_size}, overlap={cfg.chunk_overlap})",
        f"- **Dense Embedding Model:** `{cfg.embedding_model}`",
        f"- **Cross-Encoder Re-Ranker:** `{cfg.reranker_model}`",
        f"- **Generator & Judge LLM:** `openai/gpt-oss-120b` (via Groq)\n",
        "## 1. Retrieval Ablation Results (22 Answerable Queries)\n",
        ablation_df.to_markdown(index=False),
        "\n## 2. End-to-End Generation Quality (All 25 Queries incl. Unanswerable Traps)\n",
        f"- **Mean Faithfulness / Groundedness (1–5):** `{avg_faith:.2f} / 5.00`",
        f"- **Mean Answer Relevance (1–5):** `{avg_rel:.2f} / 5.00`\n",
        "## 3. Error & Failure Case Analysis (`hybrid_rerank` MRR < 1.0)\n",
    ]

    if failure_cases:
        for fc in failure_cases:
            md_lines.append(
                f"- **{fc['eval_id']} ({fc['language']} | {fc['query_type']}):** `{fc['query']}`\n"
                f"  - Expected: `{fc['expected_ids']}` | Got Top-3: `{fc['retrieved_top3']}` (MRR={fc['mrr']})"
            )
    else:
        md_lines.append("- All 22 answerable queries achieved Rank-1 retrieval (`MRR = 1.0000`)!")

    report_md_path = REPORTS_DIR / "benchmark_results.md"
    with open(report_md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    print("\n" + "=" * 60)
    print("RETRIEVAL ABLATION TABLE:")
    print(ablation_df.to_string(index=False))
    print("\nGENERATION METRICS:")
    print(f"Mean Faithfulness: {avg_faith:.2f}/5.00 | Mean Relevance: {avg_rel:.2f}/5.00")
    print(f"\nSaved full reports to:\n  - {ablation_csv}\n  - {gen_csv}\n  - {report_md_path}")


if __name__ == "__main__":
    run_benchmark(k=5)
