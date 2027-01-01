"""All settings for the student support chatbot, in one place."""

from pathlib import Path

# --- The name of the chatbot, in the letters of each language -----------
NAME = {"en": "Riya", "si": "රියා", "ta": "ரியா"}

# --- Folders and files -------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent

RAW_DIR = ROOT / "data" / "raw"
DOCUMENTS_DIR = ROOT / "data" / "documents"
SOURCES_CSV = ROOT / "data" / "sources.csv"
INDEX_DIR = ROOT / "data" / "index"
ONTOLOGY_FILE = ROOT / "ontology" / "student_support.owl"
EVALUATION_DIR = ROOT / "evaluation"

# --- Language model (runs in Ollama on this computer) -------------------
LLM_MODEL = "gemma3:4b"
LLM_OPTIONS = {
    "temperature": 0,     # always pick the most likely word
    "seed": 42,           # helps repeat the same answer
    "num_ctx": 4096,      # how many tokens the model can read at once
    "num_predict": 400,   # longest answer, in tokens
}

# --- Embedding model (turns text into vectors) --------------------------
EMBEDDING_MODEL = "intfloat/multilingual-e5-small"
QUERY_PREFIX = "query: "       # this model expects these two prefixes
PASSAGE_PREFIX = "passage: "

# --- Chunks and search --------------------------------------------------
CHUNK_WORDS = 180
CHUNK_OVERLAP = 30
TOP_K = 3
MIN_SCORE = 0.82   # chosen with evaluation/choose_cutoff.py

# --- Translation (step 14) ----------------------------------------------
TRANSLATION_MODEL = "facebook/nllb-200-distilled-600M"

# --- Labels shown beside every source -----------------------------------
LABEL_OFFICIAL = "KDU official"
LABEL_PUBLIC = "Public guidance"
LABEL_SYNTHETIC = "Synthetic sample"