import os
import json
from google import genai
from google.genai import types
from PIL import Image

from backend.core.config import settings

SCHEMA = {
    "type": "object",
    "properties": {
        "entities": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "type": {"type": "string"},
                    "description": {"type": "string"}
                },
                "required": ["id", "type", "description"]
            }
        },
        "relationships": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "source_id": {"type": "string"},
                    "target_id": {"type": "string"},
                    "type": {"type": "string"},
                    "description": {"type": "string"}
                },
                "required": ["source_id", "target_id", "type", "description"]
            }
        }
    },
    "required": ["entities", "relationships"]
}

class GeminiExtractionService:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)
        
    def extract_graph_from_image(self, image_path: str):
        prompt = '''System: You are an expert data architect. Analyze the provided document page image.
Extract all key entities (organizations, financial figures, legal clauses, components) and their relationships.
Output STRICTLY in the following JSON schema:
{
  "entities": [ {"id": "string", "type": "string", "description": "string"} ],
  "relationships": [ {"source_id": "string", "target_id": "string", "type": "string", "description": "string"} ]
}
Do not include markdown blocks.'''

        image = Image.open(image_path)
        
        response = self.client.models.generate_content(
            model='gemini-3.6-flash',
            contents=[prompt, image],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=SCHEMA,
            ),
        )
        
        try:
            return json.loads(response.text)
        except json.JSONDecodeError:
            print("Failed to decode JSON from Gemini response.")
            return {"entities": [], "relationships": []}

gemini_extraction_service = GeminiExtractionService()
