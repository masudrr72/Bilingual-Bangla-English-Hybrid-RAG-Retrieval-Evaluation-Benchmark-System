import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import json
import numpy as np
import faiss
from typing import List, Dict, Tuple
from dataclasses import dataclass
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from src.config import DATA_PROCESSED_DIR, PipelineConfig


@dataclass
class RetrievedChunk:
    chunk_id: str
    doc_id: str
    title: str
    domain: str
    text: str
    score: float
    method: str


class BilingualHybridRetriever:
    def __init__(self, chunks: List[Dict], config: PipelineConfig = PipelineConfig()):
        self.chunks = chunks
        self.config = config
        self.id_to_chunk = {c["chunk_id"]: c for c in chunks}
        self.chunk_ids = [c["chunk_id"] for c in chunks]

        # 1. Sparse Index (BM25)
        tokenized_corpus = [self._tokenize(c["text"]) for c in chunks]
        self.bm25 = BM25Okapi(tokenized_corpus)

        # 2. Dense Index (Multilingual Embeddings + FAISS)
        print(f"Loading embedding model: {config.embedding_model}...")
        self.embedder = SentenceTransformer(config.embedding_model)
        passages = [f"passage: {c['text']}" for c in chunks]
        embeddings = self.embedder.encode(passages, normalize_embeddings=True, show_progress_bar=False)
        embeddings = np.array(embeddings, dtype=np.float32)

        self.faiss_index = faiss.IndexFlatIP(embeddings.shape[1])
        self.faiss_index.add(embeddings)

        # 3. Cross-Encoder Re-Ranker (Lazy loaded when needed)
        self._reranker = None

    @property
    def reranker(self) -> CrossEncoder:
        if self._reranker is None:
            print(f"Loading cross-encoder re-ranker: {self.config.reranker_model}...")
            self._reranker = CrossEncoder(self.config.reranker_model)
        return self._reranker

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return text.lower().split()

    def search_bm25(self, query: str, top_k: int) -> List[RetrievedChunk]:
        tokenized_query = self._tokenize(query)
        scores = self.bm25.get_scores(tokenized_query)
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            c = self.chunks[idx]
            results.append(
                RetrievedChunk(
                    chunk_id=c["chunk_id"],
                    doc_id=c["doc_id"],
                    title=c["title"],
                    domain=c["domain"],
                    text=c["text"],
                    score=float(scores[idx]),
                    method="bm25",
                )
            )
        return results

    def search_dense(self, query: str, top_k: int) -> List[RetrievedChunk]:
        query_vec = self.embedder.encode([f"query: {query}"], normalize_embeddings=True)
        query_vec = np.array(query_vec, dtype=np.float32)
        scores, indices = self.faiss_index.search(query_vec, top_k)

        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue
            c = self.chunks[idx]
            results.append(
                RetrievedChunk(
                    chunk_id=c["chunk_id"],
                    doc_id=c["doc_id"],
                    title=c["title"],
                    domain=c["domain"],
                    text=c["text"],
                    score=float(score),
                    method="dense",
                )
            )
        return results

    def search_hybrid_rrf(self, query: str, top_k: int) -> List[RetrievedChunk]:
        candidates_k = self.config.top_k_candidates
        bm25_hits = self.search_bm25(query, top_k=candidates_k)
        dense_hits = self.search_dense(query, top_k=candidates_k)

        rrf_scores: Dict[str, float] = {}
        k = self.config.rrf_k

        for rank, item in enumerate(bm25_hits, start=1):
            rrf_scores[item.chunk_id] = rrf_scores.get(item.chunk_id, 0.0) + (1.0 / (k + rank))

        for rank, item in enumerate(dense_hits, start=1):
            rrf_scores[item.chunk_id] = rrf_scores.get(item.chunk_id, 0.0) + (1.0 / (k + rank))

        sorted_ids = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]

        results = []
        for chunk_id, score in sorted_ids:
            c = self.id_to_chunk[chunk_id]
            results.append(
                RetrievedChunk(
                    chunk_id=c["chunk_id"],
                    doc_id=c["doc_id"],
                    title=c["title"],
                    domain=c["domain"],
                    text=c["text"],
                    score=float(score),
                    method="hybrid_rrf",
                )
            )
        return results

    def search_hybrid_rerank(self, query: str, top_k: int) -> List[RetrievedChunk]:
        # Step 1: Fetch top candidates using Hybrid RRF
        fused_candidates = self.search_hybrid_rrf(query, top_k=self.config.top_k_candidates)
        if not fused_candidates:
            return []

        # Step 2: Score (query, passage) pairs with Cross-Encoder
        pairs = [(query, c.text) for c in fused_candidates]
        rerank_scores = self.reranker.predict(pairs)

        scored_candidates = list(zip(fused_candidates, rerank_scores))
        scored_candidates.sort(key=lambda x: x[1], reverse=True)

        results = []
        for item, score in scored_candidates[:top_k]:
            results.append(
                RetrievedChunk(
                    chunk_id=item.chunk_id,
                    doc_id=item.doc_id,
                    title=item.title,
                    domain=item.domain,
                    text=item.text,
                    score=float(score),
                    method="hybrid_rerank",
                )
            )
        return results

    def retrieve(self, query: str, mode: str = "hybrid_rerank", top_k: int = None) -> List[RetrievedChunk]:
        k = top_k or self.config.top_k_final
        if mode == "bm25":
            return self.search_bm25(query, k)
        elif mode == "dense":
            return self.search_dense(query, k)
        elif mode == "hybrid_rrf":
            return self.search_hybrid_rrf(query, k)
        elif mode == "hybrid_rerank":
            return self.search_hybrid_rerank(query, k)
        else:
            raise ValueError(f"Unknown retrieval mode: {mode}")


def load_chunks(jsonl_path: Path) -> List[Dict]:
    with open(jsonl_path, "r", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


if __name__ == "__main__":
    cfg = PipelineConfig()
    chunk_file = DATA_PROCESSED_DIR / f"chunks_{cfg.chunk_strategy}_{cfg.chunk_size}.jsonl"
    chunks = load_chunks(chunk_file)

    retriever = BilingualHybridRetriever(chunks, cfg)
    test_query = "*247# দিয়ে ক্যাশ আউট করলে কত চার্জ কাটে?"
    print(f"\nQuery: {test_query}\n" + "=" * 50)

    for mode in ["bm25", "dense", "hybrid_rrf", "hybrid_rerank"]:
        hits = retriever.retrieve(test_query, mode=mode, top_k=2)
        print(f"\n[{mode.upper()}] Top 2 Results:")
        for rank, h in enumerate(hits, 1):
            print(f"  {rank}. ({h.chunk_id} | score={h.score:.4f}): {h.text[:90]}...")
