# Phase 2: Graph Extraction Implementation Plan

## Goal Description
Implement the Graph Extraction phase of DocuGraph AI. This involves initializing a Neo4j client, passing the document images generated in Phase 1 to Google's `gemini-1.5-flash` model using a strict JSON schema prompt, and saving the extracted entities and relationships directly into Neo4j.

## Open Questions
> [!WARNING]
> - **Neo4j Setup**: Do you have a local instance of Neo4j Desktop/Docker running, or should we use Neo4j Aura (Cloud)? We will need the URI, Username, and Password for the connection.
> - **Gemini API Key**: You will need a Google Gemini API Key to use `gemini-1.5-flash`. I will assume you have one and will set it up via a `.env` file.

## Proposed Changes

We will create the database client for Neo4j and the graph extraction service utilizing the official `google-genai` SDK.

### Configuration Updates
#### [MODIFY] `backend/core/config.py`
Add environment variables for Neo4j (`NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD`) and Gemini (`GEMINI_API_KEY`).

### Database Client
#### [NEW] `backend/db/neo4j_client.py`
Initialize the official Neo4j Python driver. Implement parameterized Cypher queries to handle the ingestion of Graph data:
1. Merge `Document` nodes.
2. Merge `Entity` nodes and create `CONTAINS` edges from the Document.
3. Create `RELATES_TO` edges between Entities.

### Graph Services
#### [NEW] `backend/services/graph/gemini_extraction.py`
Implement an asynchronous function `extract_graph_from_image(image_path: str, page_num: int)`:
- Uses `gemini-1.5-flash`.
- Injects the exact System Prompt required for strict JSON extraction.
- Parses the returned JSON into Python dictionaries mapping to Entities and Relationships.

#### [NEW] `backend/phase2_run.py`
A pipeline script to:
1. Iterate over the images saved in `data/` from Phase 1.
2. Call the Gemini extraction async function.
3. Push the parsed JSON payloads directly to Neo4j.

## Verification Plan
1. **Dependencies**: Install `neo4j`, `google-genai`, and `python-dotenv` into the D drive virtual environment.
2. **Execution**: Run `phase2_run.py` on the `data/doc_001_page_1.png` file generated during Phase 1.
3. **Validation**: Check Neo4j Browser/Aura to visually verify the nodes (`Document`, `Entity`) and relationships (`CONTAINS`, `RELATES_TO`) were created accurately.
