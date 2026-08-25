import os
import sys

# Ensure the backend directory is in the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.db.neo4j_client import neo4j_client
from backend.services.graph.gemini_extraction import gemini_extraction_service

def run_phase2(document_id: str, document_name: str, data_dir: str):
    print(f"Starting Phase 2 pipeline for {document_id}")
    
    if not os.environ.get("GEMINI_API_KEY"):
        print("WARNING: GEMINI_API_KEY is not set in .env. Extraction will fail.")
        
    neo4j_client.merge_document(document_id, document_name)
    
    page_files = [f for f in os.listdir(data_dir) if f.startswith(f"{document_id}_page_") and f.endswith(".png")]
    
    if not page_files:
        print(f"No page images found for {document_id} in {data_dir}.")
        return

    for file in page_files:
        page_num_str = file.split("_page_")[1].split(".png")[0]
        page_num = int(page_num_str)
        img_path = os.path.join(data_dir, file)
        
        print(f"Extracting graph from {img_path}...")
        
        try:
            graph_data = gemini_extraction_service.extract_graph_from_image(img_path)
            entities = graph_data.get("entities", [])
            relationships = graph_data.get("relationships", [])
            
            print(f"Extracted {len(entities)} entities and {len(relationships)} relationships.")
            neo4j_client.merge_entities_and_relationships(document_id, entities, relationships, page_num)
            print("Saved to Neo4j.")
            
        except Exception as e:
            print(f"Error processing {img_path}: {e}")

    neo4j_client.close()
    print("Phase 2 pipeline completed.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Phase 2 Graph Extraction")
    parser.add_argument("--doc-id", type=str, required=True, help="Unique document ID")
    parser.add_argument("--name", type=str, required=True, help="Document name")
    
    args = parser.parse_args()
    
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    run_phase2(args.doc_id, args.name, data_dir)
