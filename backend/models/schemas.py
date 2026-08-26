from pydantic import BaseModel, Field
from typing import List, Optional, Any

class QueryRequest(BaseModel):
    query: str = Field(..., description="User's query string")

class PageResult(BaseModel):
    document_id: str
    page_num: int
    image_path: str
    score: float

class EntitySchema(BaseModel):
    id: str
    type: str
    description: str
    page_num: Optional[int] = None

class RelationshipSchema(BaseModel):
    source_id: str
    target_id: str
    type: str
    description: str

class GraphResult(BaseModel):
    entities: List[EntitySchema]
    relationships: List[RelationshipSchema]

class HybridRetrievalResponse(BaseModel):
    pages: List[PageResult]
    graph: GraphResult

class SynthesisRequest(BaseModel):
    query: str
    context: HybridRetrievalResponse
