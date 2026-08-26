from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from backend.api.routes.retrieval import router as retrieval_router
import os

app = FastAPI(
    title="DocuGraph AI API",
    description="Multimodal GraphRAG & Visual Retrieval Engine",
    version="1.0.0"
)

# Serve static data images
data_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "..", "data")
if not os.path.exists(data_dir):
    os.makedirs(data_dir)
app.mount("/data", StaticFiles(directory=data_dir), name="data")

# Configure CORS for Next.js Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"], # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(retrieval_router, prefix="/api", tags=["Retrieval"])

@app.get("/health")
def health_check():
    return {"status": "healthy"}
