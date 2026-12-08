import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import os
import time
from typing import List
from dataclasses import dataclass
from dotenv import load_dotenv
from groq import Groq
from src.retriever import RetrievedChunk, BilingualHybridRetriever, load_chunks
from src.config import DATA_PROCESSED_DIR, PipelineConfig

load_dotenv()


@dataclass
class GenerationResult:
    query: str
    answer: str
    cited_chunk_ids: List[str]
    latency_ms: float
    model: str


SYSTEM_PROMPT = """You are a strict, bilingual (Bangla & English) enterprise policy assistant for Bangladeshi services.

STRICT GROUNDING RULES:
1. Answer the user's question ONLY using the facts explicitly stated in the provided Context Passages below.
2. Do NOT use external knowledge, do NOT guess, and do NOT invent numbers, fees, or conditions.
3. If the answer is not present in the Context Passages, reply strictly with:
   - In Bangla (if query is in Bangla): "দুঃখিত, প্রদত্ত ডকুমেন্টগুলোতে এই প্রশ্নের সুনির্দিষ্ট উত্তর পাওয়া যায়নি।"
   - In English (if query is in English/Banglish): "Sorry, the provided documents do not contain enough information to answer this question."
4. Match the language of the user's query (Bangla query -> Bangla answer; English query -> English answer; Banglish query -> clear Bangla or English).
5. Always cite the exact source Chunk ID in brackets at the end of key facts, e.g., [doc_mfs_limits_chunk_01].
"""


class GroundedGenerator:
    def __init__(self, model_name: str = "openai/gpt-oss-20b"):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found! Please add it to your .env file.")
        self.client = Groq(api_key=api_key)
        self.model_name = model_name

    def generate(self, query: str, retrieved_chunks: List[RetrievedChunk]) -> GenerationResult:
        start_time = time.perf_counter()

        # Format retrieved chunks into a clean context block
        context_blocks = []
        for idx, ch in enumerate(retrieved_chunks, start=1):
            context_blocks.append(
                f"--- Passage {idx} | Chunk ID: {ch.chunk_id} | Domain: {ch.domain} ---\n{ch.text}"
            )
        context_text = "\n\n".join(context_blocks)

        user_prompt = f"""Context Passages:
{context_text}

User Question: {query}

Grounded Answer (with Chunk ID citations):"""

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.0,  # Zero creativity to prevent hallucination
            max_tokens=512,
        )

        answer_text = response.choices[0].message.content.strip()
        latency_ms = (time.perf_counter() - start_time) * 1000

        return GenerationResult(
            query=query,
            answer=answer_text,
            cited_chunk_ids=[c.chunk_id for c in retrieved_chunks],
            latency_ms=round(latency_ms, 2),
            model=self.model_name,
        )


if __name__ == "__main__":
    cfg = PipelineConfig()
    chunk_file = DATA_PROCESSED_DIR / f"chunks_{cfg.chunk_strategy}_{cfg.chunk_size}.jsonl"
    chunks = load_chunks(chunk_file)

    retriever = BilingualHybridRetriever(chunks, cfg)
    generator = GroundedGenerator()

    test_queries = [
        "*247# দিয়ে ক্যাশ আউট করলে কত চার্জ কাটে?",
        "What is the daily transaction limit if KYC is not verified?",
    ]

    for q in test_queries:
        print("\n" + "=" * 60)
        print(f"Question: {q}")
        top_chunks = retriever.retrieve(q, mode="hybrid_rerank", top_k=3)
        res = generator.generate(q, top_chunks)
        print(f"Answer ({res.latency_ms} ms):\n{res.answer}")
