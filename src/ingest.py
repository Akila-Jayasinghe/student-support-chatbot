"""Turn the chunks into vectors and store them in a FAISS index.

Run it again whenever a document changes:  python -m src.ingest
"""

import json

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src import config
from src.chunks import make_chunks

INDEX_FILE = config.INDEX_DIR / "index.faiss"
CHUNKS_FILE = config.INDEX_DIR / "chunks.json"


def load_model():
    return SentenceTransformer(config.EMBEDDING_MODEL)


def embed(model, texts, prefix):
    """Return one vector of length 1 for each text."""
    vectors = model.encode([prefix + text for text in texts],
                           normalize_embeddings=True)
    return np.asarray(vectors, dtype="float32")


def passage(chunk):
    """The text that is embedded: title and heading give it context."""
    return f"{chunk['title']}. {chunk['heading']}. {chunk['text']}"


def build_index(model, chunks):
    vectors = embed(model, [passage(chunk) for chunk in chunks],
                    config.PASSAGE_PREFIX)
    # For vectors of length 1, the inner product is the cosine similarity
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)
    return index


def save(index, chunks):
    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX_FILE))
    CHUNKS_FILE.write_text(json.dumps(chunks, ensure_ascii=False, indent=1),
                           encoding="utf-8")


def load():
    """Read the saved index and its chunks, and check that they match."""
    if not INDEX_FILE.exists() or not CHUNKS_FILE.exists():
        raise SystemExit("First run: python -m src.ingest")
    index = faiss.read_index(str(INDEX_FILE))
    chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    if index.ntotal != len(chunks):
        raise SystemExit("The index is out of date. Run: python -m src.ingest")
    return index, chunks


if __name__ == "__main__":
    all_chunks = make_chunks()
    print(f"Embedding {len(all_chunks)} chunks with {config.EMBEDDING_MODEL}")
    embedder = load_model()
    save(build_index(embedder, all_chunks), all_chunks)

    index, chunks = load()
    limit = embedder.max_seq_length
    longest = max(len(embedder.tokenizer(config.PASSAGE_PREFIX + passage(c))
                      ["input_ids"]) for c in chunks)
    print()
    print(f"Chunks:         {len(chunks)}")
    print(f"Vectors:        {index.ntotal}")
    print(f"Vector size:    {index.d}")
    print(f"Longest chunk:  {longest} tokens (the model reads {limit})")
    print(f"Saved to {config.INDEX_DIR.relative_to(config.ROOT)}")