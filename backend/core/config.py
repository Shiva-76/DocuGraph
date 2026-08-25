import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

os.environ["HF_HOME"] = r"D:\DocuGraph_Models_Cache"

class Settings(BaseSettings):
    # Qdrant settings
    QDRANT_PATH: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "data", "qdrant_db")
    COLPALI_COLLECTION_NAME: str = "colpali_pages"
    
    # ColPali settings
    COLPALI_MODEL_NAME: str = "vidore/colpali-v1.2"
    
    # PDF processing settings
    DPI: int = 300
    
    # Neo4j settings
    NEO4J_URI: str = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    NEO4J_USER: str = os.getenv("NEO4J_USER", "neo4j")
    NEO4J_PASSWORD: str = os.getenv("NEO4J_PASSWORD", "password")
    
    # Gemini settings
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

settings = Settings()
