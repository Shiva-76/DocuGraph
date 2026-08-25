from qdrant_client import QdrantClient
from qdrant_client.models import models
import os

from backend.core.config import settings

# Initialize Qdrant client
os.makedirs(settings.QDRANT_PATH, exist_ok=True)
qdrant_client = QdrantClient(path=settings.QDRANT_PATH)

def init_qdrant_collection():
    """Initializes the Qdrant collection with multi-vector MAX_SIM support."""
    collection_name = settings.COLPALI_COLLECTION_NAME
    
    # Check if collection exists
    if not qdrant_client.collection_exists(collection_name=collection_name):
        print(f"Creating collection {collection_name}...")
        qdrant_client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=128, # ColPali patch embedding size is typically 128
                distance=models.Distance.COSINE,
                multivector_config=models.MultiVectorConfig(
                    comparator=models.MultiVectorComparator.MAX_SIM,
                )
            )
        )
        print("Collection created successfully.")
    else:
        print(f"Collection {collection_name} already exists.")
