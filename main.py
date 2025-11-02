from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from pathlib import Path
import logging

# Import routers
from routes.generate import router as generate_router
from routes.files import router as files_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Validate environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required")

# Create FastAPI app
app = FastAPI(
    title="Document Generator API",
    description="Generate documents from AI prompts or direct content using Gemini AI",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure as needed for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create generated files directory
GENERATED_FILES_DIR = Path("generated_files")
GENERATED_FILES_DIR.mkdir(exist_ok=True)

# Include routers
app.include_router(generate_router)
app.include_router(files_router)

@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Document Generator API is running",
        "version": "2.0.0",
        "endpoints": {
            "generate_from_prompt": "/generate/",
            "generate_from_content": "/generate/direct",
            "task_status": "/generate/status/{task_id}",
            "list_tasks": "/generate/tasks",
            "download_file": "/files/download/{filename}",
            "list_files": "/files/list",
            "delete_file": "/files/delete/{filename}",
            "api_docs": "/docs"
        },
        "features": [
            "AI content generation using Gemini (Background Processing)",
            "DOC and PDF file generation",
            "Support for long content (no truncation)",
            "File management (list, download, delete)",
            "Background task processing with status tracking",
            "Immediate API responses"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        from services.gemini_service import GeminiService
        gemini_service = GeminiService()
        available_models = gemini_service.list_available_models()
        
        return {
            "status": "healthy",
            "gemini_api_configured": bool(GEMINI_API_KEY),
            "generated_files_dir": str(GENERATED_FILES_DIR),
            "generated_files_dir_exists": GENERATED_FILES_DIR.exists(),
            "available_gemini_models": available_models[:5] if available_models else []  # Show first 5 models
        }
    except Exception as e:
        return {
            "status": "healthy",
            "gemini_api_configured": bool(GEMINI_API_KEY),
            "generated_files_dir": str(GENERATED_FILES_DIR),
            "generated_files_dir_exists": GENERATED_FILES_DIR.exists(),
            "gemini_error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)