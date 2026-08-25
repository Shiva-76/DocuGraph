# DocuGraph AI Implementation Plan

## Goal Description
Set up the modular directory structure for DocuGraph AI and complete Phase 1: ColPali Ingestion & Qdrant Pipeline. 

This phase will focus on setting up the backend structure, preparing the environment, writing the PDF-to-image processing logic, running ColPali to generate multi-vector embeddings, and storing them in Qdrant using the `MAX_SIM` config.

## Open Questions
> [!WARNING]
> - Do you have a Qdrant instance running locally (e.g., via Docker), or should we use Qdrant Cloud or the in-memory/local-file version for this initial phase? 
> - Are you okay with using `pip` inside the `.venv` we created for dependency management, or do you prefer `poetry`/`uv`?

## Proposed Changes

We will establish a modular, production-ready directory structure that separates concerns for the backend services, preparing for the FastAPI integration in Phase 3.

### Directory Structure Creation
I will create the following layout:

```text
c:\Users\Shiva\OneDrive\Desktop\DocuGraph\
├── backend/
│   ├── api/                 # Will hold FastAPI routes later
│   ├── core/                # Configuration and environment variables
│   │   └── config.py
│   ├── services/
│   │   ├── ingestion/       # Phase 1 logic
│   │   │   ├── pdf_processor.py      # Uses pdf2image
│   │   │   └── colpali_service.py    # ColPali embedding logic
│   │   ├── graph/           # Phase 2 logic
│   │   └── retrieval/       # Phase 3 & 4 logic
│   ├── db/                  # Database clients
│   │   ├── qdrant_client.py          # Qdrant init & config
│   │   └── neo4j_client.py
│   ├── models/              # Pydantic schemas
│   │   └── schemas.py
│   ├── main.py              # FastAPI entry point
│   └── requirements.txt
├── frontend/                # Next.js app (Phase 5)
├── data/                    # Sample PDFs and output data
└── architecture.md          # Tracks progress
```

### Backend - Core and DB Setup
#### [NEW] [config.py](file:///c:/Users/Shiva/OneDrive/Desktop/DocuGraph/backend/core/config.py)
Will store Qdrant and ColPali configuration parameters (e.g., model name, collection name, vector size).

#### [NEW] [qdrant_client.py](file:///c:/Users/Shiva/OneDrive/Desktop/DocuGraph/backend/db/qdrant_client.py)
Will initialize the Qdrant client and create the `colpali_pages` collection with the multi-vector `MAX_SIM` configuration.

### Backend - Ingestion Pipeline (Phase 1)
#### [NEW] [pdf_processor.py](file:///c:/Users/Shiva/OneDrive/Desktop/DocuGraph/backend/services/ingestion/pdf_processor.py)
Will implement the PDF splitting functionality using `pdf2image` to convert a sample PDF into high-DPI images.

#### [NEW] [colpali_service.py](file:///c:/Users/Shiva/OneDrive/Desktop/DocuGraph/backend/services/ingestion/colpali_service.py)
Will implement the integration with the `vidore/colpali` Hugging Face model to generate multi-vector embeddings from the page images.

#### [NEW] [phase1_run.py](file:///c:/Users/Shiva/OneDrive/Desktop/DocuGraph/backend/phase1_run.py)
A script to tie it all together: Load a sample PDF, run the processor, generate embeddings, and upsert them to Qdrant.

## Verification Plan
1. **Directory Structure**: Verify folders and files are created.
2. **Dependencies**: Install required packages (`pdf2image`, `qdrant-client`, `transformers`, `torch`, `Pillow`) in `.venv`.
3. **Execution**: Run `phase1_run.py` on a sample PDF.
4. **Validation**: Check Qdrant collection to ensure the vectors have been upserted correctly with the multi-vector setup.
