import json
import asyncio
from typing import AsyncGenerator
from PIL import Image
from google import genai
from backend.core.config import settings
from backend.models.schemas import HybridRetrievalResponse

class GeminiSynthesizer:
    def __init__(self):
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY)

    async def stream_synthesis(self, query: str, context: HybridRetrievalResponse) -> AsyncGenerator[str, None]:
        # Load images
        images = []
        for page in context.pages:
            try:
                images.append(Image.open(page.image_path))
            except Exception as e:
                print(f"Error loading image {page.image_path}: {e}")

        # Format graph context
        graph_json = context.graph.model_dump_json(indent=2)

        prompt = f"""System: You are DocuGraph AI, a highly advanced multimodal synthesis engine.
You are provided with a user query, a set of relevant document page images, and a graph knowledge context (JSON) extracted from those pages.

Your goal is to answer the user query based ONLY on the provided context.
When you reference visual elements like tables, charts, or specific paragraphs from the images, you MUST provide spatial bounding box citations in the format [ymin, xmin, ymax, xmax] (normalized coordinates between 0 and 1000).

User Query: {query}

Graph Context:
{graph_json}
"""
        contents = [prompt] + images

        try:
            # Use generate_content_stream and yield chunks asynchronously
            response_stream = await asyncio.to_thread(
                self.client.models.generate_content_stream,
                model='gemini-3.6-flash',
                contents=contents
            )
            
            for chunk in response_stream:
                if chunk.text:
                    yield f"data: {json.dumps({'text': chunk.text})}\n\n"
                    # Add a small sleep to prevent event loop blocking
                    await asyncio.sleep(0.01)
                    
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
            yield "data: [DONE]\n\n"

gemini_synthesizer = GeminiSynthesizer()
