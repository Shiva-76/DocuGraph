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
*(Pending Implementation)*

## Phase 4: Gemini 1.5 Pro Synthesis & Bounding Boxes
*(Pending Implementation)*

## Phase 5: Next.js Frontend Visualization
*(Pending Implementation)*
