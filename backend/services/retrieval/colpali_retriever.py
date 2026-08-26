import torch
from backend.core.config import settings
from backend.db.qdrant_client import qdrant_client
from backend.models.schemas import PageResult

try:
    from colpali_engine.models import ColPali, ColPaliProcessor
except ImportError:
    pass

class ColPaliRetriever:
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        # Delay initialization of the heavy model until needed, or assume it runs on startup
        self.model = None
        self.processor = None

    def _load_model(self):
        if self.model is None:
            print(f"Loading ColPali model for retrieval: {settings.COLPALI_MODEL_NAME}...")
            self.model = ColPali.from_pretrained(
                settings.COLPALI_MODEL_NAME,
                torch_dtype=torch.bfloat16 if self.device == "cuda" else torch.float32,
                device_map=self.device
            ).eval()
            self.processor = ColPaliProcessor.from_pretrained(settings.COLPALI_MODEL_NAME)

    def search_pages(self, query: str, top_k: int = 3) -> list[PageResult]:
        self._load_model()
        
        with torch.no_grad():
            batch_queries = self.processor.process_queries([query]).to(self.device)
            outputs = self.model(**batch_queries)
            query_emb = outputs[0].cpu().numpy().tolist()

        # Search Qdrant
        search_result = qdrant_client.query_points(
            collection_name=settings.COLPALI_COLLECTION_NAME,
            query=query_emb,
            limit=top_k,
        )

        pages = []
        for point in search_result.points:
            pages.append(
                PageResult(
                    document_id=point.payload.get("document_id"),
                    page_num=point.payload.get("page_number"),
                    image_path=point.payload.get("image_path"),
                    score=point.score
                )
            )
            
        return pages

colpali_retriever = ColPaliRetriever()
