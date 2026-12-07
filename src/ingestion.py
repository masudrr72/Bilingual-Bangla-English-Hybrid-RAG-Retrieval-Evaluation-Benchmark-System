import sys
from pathlib import Path
import json
import regex as re
from dataclasses import dataclass, asdict
from typing import List
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from bnunicodenormalizer import Normalizer
from src.config import DATA_RAW_DIR, DATA_PROCESSED_DIR, PipelineConfig

bn_normalizer = Normalizer()


@dataclass
class Chunk:
    chunk_id: str
    doc_id: str
    title: str
    domain: str
    text: str
    char_count: int


def normalize_bilingual_text(text: str) -> str:
    """
    Cleans noisy Bangla, English, and code-mixed (Banglish) text:
    1. Removes zero-width characters & control artifacts.
    2. Strips synthetic/OCR banner noise lines.
    3. Applies Bangla Unicode normalization word-by-word while preserving English & digits.
    """
    # Remove zero-width non-joiners/joiners and BOM
    text = re.sub(r"[\u200b\u200c\u200d\ufeff]", "", text)

    # Remove OCR/header/footer noise lines
    noise_patterns = [
        r"^---.*---$",
        r"^===.*===$",
        r"^\[OCR ARTIFACT:.*\]$",
        r"^### NOISE_LINE.*###$",
    ]
    cleaned_lines = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if any(re.match(pat, stripped) for pat in noise_patterns):
            continue
        cleaned_lines.append(stripped)

    cleaned_text = "\n".join(cleaned_lines)

    # Normalize Bangla tokens while keeping English words, numbers, and punctuation intact
    normalized_tokens = []
    for token in cleaned_text.split(" "):
        # Check if token contains Bangla Unicode block characters (\u0980-\u09FF)
        if re.search(r"[\u0980-\u09FF]", token):
            res = bn_normalizer(token)
            norm_word = res.get("normalized") if res and res.get("normalized") else token
            normalized_tokens.append(norm_word)
        else:
            normalized_tokens.append(token)

    result = " ".join(normalized_tokens)
    result = re.sub(r"[ \t]+", " ", result)
    result = re.sub(r"\n{3,}", "\n\n", result)
    return result.strip()


def fixed_size_chunker(text: str, chunk_size: int, overlap: int) -> List[str]:
    chunks = []
    start = 0
    text_len = len(text)
    while start < text_len:
        end = min(start + chunk_size, text_len)
        chunks.append(text[start:end].strip())
        if end == text_len:
            break
        start += max(1, chunk_size - overlap)
    return [c for c in chunks if c]


def recursive_bilingual_chunker(text: str, chunk_size: int, overlap: int) -> List[str]:
    """
    Splits text respecting paragraph breaks, Bangla Dari (।), English periods, and newlines.
    """
    separators = ["\n\n", "\n", "। ", ". ", " "]

    def _split(segment: str, sep_idx: int) -> List[str]:
        if len(segment) <= chunk_size or sep_idx >= len(separators):
            return [segment.strip()] if segment.strip() else []

        sep = separators[sep_idx]
        parts = segment.split(sep)
        merged_chunks = []
        current = ""

        for part in parts:
            piece = part if sep == " " else (part + sep.strip())
            if len(current) + len(piece) + 1 <= chunk_size:
                current = f"{current} {piece}".strip()
            else:
                if current:
                    merged_chunks.append(current)
                if len(piece) > chunk_size:
                    merged_chunks.extend(_split(piece, sep_idx + 1))
                    current = ""
                else:
                    current = piece

        if current:
            merged_chunks.append(current)
        return merged_chunks

    raw_chunks = _split(text, 0)

    # Apply character overlap between adjacent chunks
    if overlap <= 0 or len(raw_chunks) <= 1:
        return raw_chunks

    overlapped = [raw_chunks[0]]
    for i in range(1, len(raw_chunks)):
        prev_tail = raw_chunks[i - 1][-overlap:]
        combined = f"{prev_tail} {raw_chunks[i]}".strip()
        overlapped.append(combined)
    return overlapped


def run_ingestion(config: PipelineConfig = PipelineConfig()) -> List[Chunk]:
    DATA_PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    all_chunks: List[Chunk] = []

    raw_files = sorted(DATA_RAW_DIR.glob("*.json"))
    if not raw_files:
        raise FileNotFoundError(f"No raw files found in {DATA_RAW_DIR}. Run generate_data.py first.")

    for file_path in raw_files:
        with open(file_path, "r", encoding="utf-8") as f:
            doc = json.load(f)

        clean_text = normalize_bilingual_text(doc["content"])

        if config.chunk_strategy == "fixed":
            text_chunks = fixed_size_chunker(clean_text, config.chunk_size, config.chunk_overlap)
        else:
            text_chunks = recursive_bilingual_chunker(clean_text, config.chunk_size, config.chunk_overlap)

        for idx, chunk_text in enumerate(text_chunks):
            chunk_obj = Chunk(
                chunk_id=f"{doc['doc_id']}_chunk_{idx:02d}",
                doc_id=doc["doc_id"],
                title=doc["title"],
                domain=doc["domain"],
                text=chunk_text,
                char_count=len(chunk_text),
            )
            all_chunks.append(chunk_obj)

    output_path = DATA_PROCESSED_DIR / f"chunks_{config.chunk_strategy}_{config.chunk_size}.jsonl"
    with open(output_path, "w", encoding="utf-8") as f:
        for ch in all_chunks:
            f.write(json.dumps(asdict(ch), ensure_ascii=False) + "\n")

    print(f"Processed {len(raw_files)} docs into {len(all_chunks)} chunks -> {output_path}")
    return all_chunks


if __name__ == "__main__":
    run_ingestion()
