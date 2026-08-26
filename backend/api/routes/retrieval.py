import asyncio
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from backend.models.schemas import QueryRequest, HybridRetrievalResponse, SynthesisRequest
from backend.services.retrieval.colpali_retriever import colpali_retriever
from backend.services.retrieval.neo4j_retriever import neo4j_retriever
from backend.services.synthesis.gemini_synthesizer import gemini_synthesizer

router = APIRouter()

@router.post("/retrieve", response_model=HybridRetrievalResponse)
async def hybrid_retrieve(request: QueryRequest):
    """
    Hybrid Retrieval Endpoint:
    Simultaneously queries Qdrant (via ColPali multi-vector MaxSim) and Neo4j (via Text-to-Cypher)
    to return a combined Graph + Vision response for downstream synthesis.
    """
    try:
        # Run both retrieval pipelines concurrently
        pages_task = asyncio.to_thread(colpali_retriever.search_pages, request.query, top_k=3)
        graph_task = asyncio.to_thread(neo4j_retriever.search_graph, request.query)
        
        pages_result, graph_result = await asyncio.gather(pages_task, graph_task)
        
        return HybridRetrievalResponse(
            pages=pages_result,
            graph=graph_result
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/synthesize")
async def synthesize(request: SynthesisRequest):
    """
    Synthesis Endpoint:
    Takes the HybridRetrievalResponse context and the original query, 
    passes them into Gemini, and streams the answer with bounding boxes via SSE.
    """
    return StreamingResponse(
        gemini_synthesizer.stream_synthesis(request.query, request.context),
        media_type="text/event-stream"
    )
