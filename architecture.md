# DocuGraph AI Architecture

This document tracks the details of what has been implemented and how it is done after every phase of the DocuGraph AI project.

## Phase 1: ColPali Ingestion & Qdrant Pipeline
*(Phase 1 fully complete and verified)*

**What was done:**
- **Directory Migration:** Established a modular `backend` and `frontend` directory structure on the D drive to accommodate large models.
- **Local Poppler Integration:** Developed a robust PDF conversion module using `pdf2image` with dynamic local Poppler binary resolution (bypassing the need for system-level PATH installations on Windows).
- **Qdrant Initialization:** Integrated `qdrant-client` targeting local file storage (`data/qdrant_db`) and initialized a `colpali_pages` collection configured for multi-vector `MAX_SIM` late interaction retrieval.
- **Vision-Language Model Setup:** Configured the official `colpali-engine` to load the 3-billion parameter `vidore/colpali-v1.2` Vision-Language Model. Caching was routed specifically to the D drive via the `HF_HOME` environment variable to prevent C-drive disk space exhaustion.
- **Pipeline Script:** Developed `phase1_run.py` to orchestrate the end-to-end ingestion flow.

**Detailed Data Flow:**
1. **Input:** `phase1_run.py` receives a PDF file path and a unique `document_id`.
2. **Splitting:** The `pdf_processor.py` locates the portable Poppler binaries and splits the PDF into high-resolution (300 DPI) PIL images.
3. **Saving State:** The images are temporarily saved to `data/<document_id>_page_<N>.png` to be passed as raw visual context for downstream synthesis in Phase 4.
4. **Encoding:** The images are passed to `colpali_service.py`. The `ColPaliProcessor` safely processes the images (injecting a dummy text prompt required by PaliGemma), and the 10GB `ColPali` model performs a forward pass to encode the visual layouts and text into a massive multi-vector tensor array (num_patches × 128 dimensions).
5. **Upsertion:** The tensors are converted to Python lists, wrapped in a Qdrant `PointStruct` containing metadata (document ID, page number, image path), and pushed into the Qdrant `MAX_SIM` collection.

## Phase 2: Graph Extraction via Gemini & Neo4j
*(Phase 2 fully complete and verified)*

**What was done:**
- **Database Client:** Initialized Neo4j Python driver in `backend/db/neo4j_client.py` using parameterized Cypher queries to handle node merges (`Document`, `Entity`) and relationship creation (`CONTAINS`, `RELATES_TO`).
- **Graph Extraction Service:** Implemented asynchronous parsing using the Google GenAI SDK and `gemini-1.5-flash` in `backend/services/graph/gemini_extraction.py`, using strict JSON schemas to extract entities and relationships.
- **Pipeline Script:** Developed `backend/phase2_run.py` to iterate over document images, invoke Gemini extraction, and sync directly to Neo4j.

**Detailed Data Flow:**
1. **Input:** `backend/phase2_run.py` receives a `document_id`, `document_name`, and the path to the `data/` directory where Phase 1 saved the page images.
2. **Document Node Creation:** The script connects to the Neo4j instance using the `Neo4jClient` and executes a `MERGE` statement to ensure the root `Document` node exists for this `document_id`.
3. **Iteration & VLM Inference:** For each page image (`<document_id>_page_<N>.png`), the image is loaded via PIL and passed to Google's `gemini-3.6-flash` model alongside a highly strict System Prompt enforcing a specific JSON schema.
4. **Structured JSON Parsing:** The VLM analyzes the visual layout, tables, and text, and returns a structured JSON payload containing two lists: `entities` (organizations, financial figures, clauses) and `relationships` (source_id, target_id, type).
5. **Graph Ingestion:** The `neo4j_client.py` receives the parsed JSON lists and executes two parameterized Cypher queries via the Neo4j Python driver:
   - It `UNWIND`s the entities array, merging `Entity` nodes and creating `[:CONTAINS]` edges from the parent `Document` node to each entity.
   - It `UNWIND`s the relationships array, matching the source and target entities, and merging `[:RELATES_TO]` edges with dynamic descriptions and types between them.

## Phase 3: FastAPI Gateway & Hybrid Retrieval Engine
*(Phase 3 fully complete and verified)*

**What was done:**
- **Pydantic Schemas:** Defined strict `QueryRequest`, `PageResult`, `GraphResult`, and `HybridRetrievalResponse` schemas in `backend/models/schemas.py`.
- **ColPali Retriever:** Implemented `backend/services/retrieval/colpali_retriever.py` to embed user text queries using `vidore/colpali-v1.2` and search the Qdrant `MAX_SIM` collection.
- **Neo4j Text-to-Cypher:** Implemented `backend/services/retrieval/neo4j_retriever.py` using `gemini-3.6-flash` to dynamically generate Cypher queries and extract subgraphs.
- **API Router:** Built `backend/api/routes/retrieval.py` which leverages `asyncio.gather` to hit both vector and graph databases concurrently, drastically reducing retrieval latency.
- **FastAPI Core:** Initialized the server in `backend/api/main.py` with CORS enabled for the Next.js frontend, exposing the `POST /api/retrieve` endpoint.

## Phase 4: Gemini Synthesis & Bounding Boxes
*(Phase 4 fully complete and verified)*

**What was done:**
- **Synthesis API Route:** Added the `POST /api/synthesize` endpoint to `backend/api/routes/retrieval.py` which accepts a `SynthesisRequest` containing the user's query and the `HybridRetrievalResponse` context. It returns a `StreamingResponse` for SSE delivery.
- **Synthesizer Service:** Created `backend/services/synthesis/gemini_synthesizer.py`. It uses the `gemini-3.6-flash` model to asynchronously process the text query, the visual pages from Qdrant, and the JSON graph context from Neo4j.
- **Bounding Box Citations:** Enforced spatial bounding box extractions directly via the system prompt (`[ymin, xmin, ymax, xmax]`), allowing the VLM to cite the exact pixel regions of the original PDF images that it used to generate its answer.

## Phase 5: Next.js Frontend Visualization
*(Phase 5 fully complete and verified)*

**What was done:**
- **App Router Initialization:** Created a Next.js frontend in `frontend/` with standard React dependencies (`lucide-react`, `framer-motion`, `react-force-graph-2d`).
- **Premium Glassmorphism UI:** Implemented a modern, dark-mode design system in `globals.css` using custom Tailwind utilities, glowing text gradients, and radial backgrounds.
- **ChatPanel Component:** Handles user input, requests retrieval data from the backend, initiates the SSE fetch for synthesis, and dynamically parses `[ymin, xmin, ymax, xmax]` patterns into interactive hoverable tags.
- **DocumentViewer Component:** Renders the retrieved `.png` page image from the backend static mount, and overlays an SVG glowing red box using absolute positioning mapped to the normalized coordinates.
- **GraphViewer Component:** Dynamically imports the client-side `react-force-graph-2d` canvas and visualizes the structured Neo4j graph nodes (Document/Entity) and relationships.
