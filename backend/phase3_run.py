import uvicorn
import os
import sys

# Ensure the backend directory is in the path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    print("Starting DocuGraph AI API Gateway...")
    uvicorn.run("backend.api.main:app", host="0.0.0.0", port=8000, reload=True)
