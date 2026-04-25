import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))

RAG_DATA_DIR = os.path.join(BASE_DIR, "rag_data")
CHROMA_DIR = os.path.join(BASE_DIR, "chroma_db")

os.makedirs(RAG_DATA_DIR, exist_ok=True)
os.makedirs(CHROMA_DIR, exist_ok=True)

COLLECTION_NAME = "fitness_docs"

# Retrieval config
TOP_K = 4

# Memory
MAX_HISTORY = 6