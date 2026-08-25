import torch
from PIL import Image
from typing import List
from qdrant_client.models import PointStruct
import uuid

from backend.core.config import settings
from backend.db.qdrant_client import qdrant_client

try:
    from colpali_engine.models import ColPali, ColPaliProcessor
except ImportError:
    pass

class ColPaliService:
    def __init__(self):
        print(f"Loading ColPali model: {settings.COLPALI_MODEL_NAME}...")
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        self.model = ColPali.from_pretrained(
            settings.COLPALI_MODEL_NAME,
            torch_dtype=torch.bfloat16 if self.device == "cuda" else torch.float32,
            device_map=self.device
        ).eval()
        
        self.processor = ColPaliProcessor.from_pretrained(settings.COLPALI_MODEL_NAME)
        print(f"Model loaded on {self.device}.")

    def encode_pages(self, images: List[Image.Image]) -> List[list]:
        """Encodes a list of PIL Images into multi-vector embeddings using ColPali."""
        print(f"Encoding {len(images)} pages...")
        embeddings = []
        with torch.no_grad():
            for img in images:
                # Process images
                batch_images = self.processor(
                    images=[img],
                    text="", # Added text parameter
                    return_tensors="pt"
                ).to(self.device)
                
                # Forward pass
                outputs = self.model(**batch_images)
                
                emb_tensor = outputs if isinstance(outputs, torch.Tensor) else outputs[0]
                
                # Need to be list of lists for multi-vector Qdrant
                emb_list = emb_tensor[0].cpu().numpy().tolist()
                embeddings.append(emb_list)
        return embeddings

    def upsert_to_qdrant(self, document_id: str, embeddings: List[list], images: List[Image.Image]):
        """Upserts multi-vector embeddings to Qdrant collection."""
        print(f"Upserting {len(embeddings)} page vectors for document {document_id} to Qdrant...")
        
        points = []
        for i, emb in enumerate(embeddings):
            page_number = i + 1
            image_path = f"data/{document_id}_page_{page_number}.png"
            
            point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"{document_id}_page_{page_number}"))
            
            points.append(
                PointStruct(
                    id=point_id,
                    vector=emb,  # multi-vector list of lists
                    payload={
                        "document_id": document_id,
                        "page_number": page_number,
                        "image_path": image_path
                    }
                )
            )
            
        qdrant_client.upsert(
            collection_name=settings.COLPALI_COLLECTION_NAME,
            points=points
        )
        print("Upsert complete.")

