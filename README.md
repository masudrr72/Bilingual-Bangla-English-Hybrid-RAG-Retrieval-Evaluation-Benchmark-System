# 🔍 Bilingual (Bangla–English) Hybrid RAG & Retrieval Evaluation Benchmark System

A production-grade Retrieval-Augmented Generation (RAG) and automated evaluation suite engineered for **noisy Bangla, English, and code-mixed (Banglish)** enterprise documents across Bangladeshi Fintech (MFS), Telecom, E-Commerce, Corporate HR, and Agri-Fintech domains.

---

## 🎯 Motivation & Engineering Focus
Standard RAG prototypes fail on real-world Bangladeshi enterprise text due to broken Bangla Unicode conjuncts, zero-width artifacts, OCR noise, and cross-lingual queries (e.g., asking in Banglish over Bangla policy documents). This repository demonstrates:
1. **Bangla-Aware Ingestion (`src/ingestion.py`):** Unicode normalization (`bnunicodenormalizer`), regex OCR/artifact stripping, and sentence-aware recursive chunking (`।`, `.`, `\n\n`).
2. **Multi-Stage Hybrid Retrieval (`src/retriever.py`):** Combines **BM25** (exact USSD codes & numeric matching) with **Multilingual Dense Embeddings** (`intfloat/multilingual-e5-small` + FAISS) via **Reciprocal Rank Fusion (RRF)**, followed by **Cross-Encoder Re-Ranking** (`BAAI/bge-reranker-v2-m3`).
3. **Strict Hallucination Guardrails (`src/generator.py`):** Enforces zero-temperature grounded generation with mandatory `[chunk_id]` citations and explicit refusal on unanswerable queries.
4. **Automated Ablation & LLM-as-a-Judge (`src/evaluate.py`):** Benchmarks retrieval pipelines (`Hit@5`, `MRR`, `NDCG@5`, latency) and evaluates end-to-end Faithfulness & Relevance across a 25-question golden dataset.

---

## 📊 Experimental Benchmark Results

### 1. Retrieval Ablation Study (22 Answerable Queries, K=5)

| Retrieval Pipeline | Hit@5 | MRR | NDCG@5 | Avg Latency (ms) |
| :--- | :---: | :---: | :---: | :---: |
| `bm25` (Sparse Lexical) | 0.9091 | 0.7841 | 0.7949 | **0.15** |
| `dense` (Multilingual E5-Small) | 1.0000 | 0.8939 | 0.9210 | 14.21 |
| `hybrid_rrf` (BM25 + Dense RRF) | 1.0000 | 0.8523 | 0.8690 | 14.59 |
| **`hybrid_rerank` (RRF + BGE-M3 Reranker)** | **1.0000** | **0.9318** | **0.9497** | 5901.87 |

### 2. End-to-End Generation Quality (25 Queries incl. Unanswerable Traps)
- **Mean Faithfulness / Groundedness:** `4.44 / 5.00`
- **Mean Answer Relevance:** `4.44 / 5.00`

### 3. Key Research Takeaways ("What Worked & Trade-offs")
- **Why Hybrid + Re-Ranking Wins:** Pure lexical search (`bm25`) missed ~9.1% of semantic/cross-lingual queries (`Hit@5 = 0.9091`), while `hybrid_rerank` achieved **100% recall (`Hit@5 = 1.00`)** and boosted **MRR by +18.8%** over BM25 (`0.7841 -> 0.9318`).
- **Latency vs. Precision Trade-off:** Cross-encoder re-ranking adds ~5.9s latency on CPU. For latency-critical production APIs (<20ms), `dense` or `hybrid_rrf` provides strong baseline recall; for high-stakes financial/policy accuracy, `hybrid_rerank` is optimal.

---

## 🚀 Quickstart (Local Setup)

```bash
# 1. Clone repository & create virtual environment
git clone https://github.com<your-username>/bilingual-hybrid-rag-eval.git
cd bilingual-hybrid-rag-eval
python -m venv venv
venv\Scripts\activate  # On Linux/Mac: source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure Groq API key
cp .env.example .env
# Edit .env and add: GROQ_API_KEY=your_key_here

# 4. Run full pipeline & launch Streamlit dashboard
python -m src.generate_data
python -m src.ingestion
python -m src.build_eval_dataset
python -m src.evaluate
streamlit run app.py
```


🌐 Live Interactive Demo

Test the bilingual retrieval engine and explore the automated evaluation charts directly in your browser:
👉 Launch Bilingual Hybrid RAG & Benchmark App: https://bilingual-rag-retriever-by-mr.streamlit.app
• Tab 1 (Interactive Q&A): Query noisy Bangla, English, and Banglish documents across 5 Bangladeshi domains (Fintech/MFS, Telecom, E-Commerce, HR, Agri-Fintech) and compare BM25, Dense, Hybrid RRF, and Hybrid + Cross-Encoder Re-Ranking in real time.
• Tab 2 (Evaluation & Ablation Dashboard): Inspect interactive Plotly comparisons (Hit@5, MRR, NDCG@5, latency) and full 25-query LLM-as-a-Judge faithfulness logs.

