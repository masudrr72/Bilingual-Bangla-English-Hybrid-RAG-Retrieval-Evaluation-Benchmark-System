# Bilingual (Bangla-English) Hybrid RAG Benchmark Report

- **Chunking Strategy:** `recursive` (size=450, overlap=80)
- **Dense Embedding Model:** `intfloat/multilingual-e5-small`
- **Cross-Encoder Re-Ranker:** `BAAI/bge-reranker-v2-m3`
- **Generator & Judge LLM:** `openai/gpt-oss-120b` (via Groq)

## 1. Retrieval Ablation Results (22 Answerable Queries)

| Retrieval Pipeline   |   Hit@5 |    MRR |   NDCG@5 |   Avg Latency (ms) |
|:---------------------|--------:|-------:|---------:|-------------------:|
| bm25                 |  0.9091 | 0.7841 |   0.7949 |               0.15 |
| dense                |  1      | 0.8939 |   0.921  |              14.21 |
| hybrid_rrf           |  1      | 0.8523 |   0.869  |              14.59 |
| hybrid_rerank        |  1      | 0.9318 |   0.9497 |            5901.87 |

## 2. End-to-End Generation Quality (All 25 Queries incl. Unanswerable Traps)

- **Mean Faithfulness / Groundedness (1–5):** `4.44 / 5.00`
- **Mean Answer Relevance (1–5):** `4.44 / 5.00`

## 3. Error & Failure Case Analysis (`hybrid_rerank` MRR < 1.0)

- **Q11 (Bangla | exclusion_rule):** `DeshiMart-এ কোন কোন পণ্য ফেরত বা রিটার্ন করা যায় না?`
  - Expected: `['doc_ecommerce_return_chunk_01']` | Got Top-3: `['doc_ecommerce_return_chunk_00', 'doc_ecommerce_return_chunk_01', 'doc_ecommerce_return_chunk_02']` (MRR=0.5)
- **Q13 (Bangla | numeric_rule):** `০% ইএমআই (EMI) সুবিধা পেতে সর্বনিম্ন কত টাকার পণ্য কিনতে হবে এবং ডেবিট কার্ডে কি এটি পাওয়া যাবে?`
  - Expected: `['doc_ecommerce_return_chunk_04']` | Got Top-3: `['doc_ecommerce_return_chunk_03', 'doc_ecommerce_return_chunk_04', 'doc_telecom_roaming_chunk_00']` (MRR=0.5)
- **Q20 (Bangla | numeric_terms):** `কৃষিব্যাংক ডিজিটাল ক্ষুদ্রঋণের সর্বনিম্ন ও সর্বোচ্চ পরিমাণ এবং সুদের হার কত?`
  - Expected: `['doc_agri_loan_chunk_01']` | Got Top-3: `['doc_agri_loan_chunk_00', 'doc_agri_loan_chunk_01', 'doc_ecommerce_return_chunk_03']` (MRR=0.5)