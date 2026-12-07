from pathlib import Path
from pydantic import BaseModel

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_RAW_DIR = ROOT_DIR / "data" / "raw"
DATA_PROCESSED_DIR = ROOT_DIR / "data" / "processed"
EVAL_DATASET_PATH = ROOT_DIR / "data" / "eval_dataset.json"
REPORTS_DIR = ROOT_DIR / "reports"


class PipelineConfig(BaseModel):
    # Embedding & Re-ranker Models
    embedding_model: str = "intfloat/multilingual-e5-small"
    reranker_model: str = "BAAI/bge-reranker-v2-m3"

    # Chunking Hyperparameters (Experimentally tunable)
    chunk_strategy: str = "recursive"  
    chunk_size: int = 450              
    chunk_overlap: int = 80           

    # Retrieval Parameters
    top_k_candidates: int = 15         # Candidates fetched before fusion/re-ranking
    top_k_final: int = 5               # Final chunks passed to LLM & metrics
    rrf_k: int = 60                    # RRF smoothing constant
