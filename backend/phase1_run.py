import os
import sys

# Ensure the backend directory is in the path so imports work correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.db.qdrant_client import init_qdrant_collection
from backend.services.ingestion.pdf_processor import process_pdf
from backend.services.ingestion.colpali_service import ColPaliService

def run_phase1(pdf_path: str, document_id: str):
    print(f"Starting Phase 1 pipeline for {pdf_path}")
    
    # 1. Init Qdrant
    init_qdrant_collection()
    
    # 2. Process PDF to images
    images = process_pdf(pdf_path)
    
    # Save images to data folder for later use
    data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
    os.makedirs(data_dir, exist_ok=True)
    
    for i, img in enumerate(images):
        page_num = i + 1
        img_path = os.path.join(data_dir, f"{document_id}_page_{page_num}.png")
        img.save(img_path)
        print(f"Saved {img_path}")
        
    # 3. Initialize ColPali Service and Encode
    colpali_service = ColPaliService()
    embeddings = colpali_service.encode_pages(images)
    
    # 4. Upsert to Qdrant
    colpali_service.upsert_to_qdrant(document_id, embeddings, images)
    
    print("Phase 1 pipeline completed successfully.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Phase 1 Ingestion")
    parser.add_argument("--pdf", type=str, required=True, help="Path to the PDF file")
    parser.add_argument("--doc-id", type=str, required=True, help="Unique document ID")
    args = parser.parse_args()
    
    run_phase1(args.pdf, args.doc_id)
