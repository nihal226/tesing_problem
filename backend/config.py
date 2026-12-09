
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Qdrant configuration
QDRANT_PATH = BASE_DIR / "data" / "vector_db"
COLLECTION_NAME = "nitc_documents"

# Embedding configuration
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384
BATCH_SIZE = 32

# Chunking configuration
CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# Retrieval configuration
TOP_K = 5
