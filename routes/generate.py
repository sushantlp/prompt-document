from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Literal
import logging
from datetime import datetime

from services.gemini_service import GeminiService
from services.document_service import DocumentService

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/generate", tags=["generate"])

class GenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1, max_length=10000, description="Prompt for content generation")
    file_type: Literal["doc", "pdf", "both"] = Field(default="both", description="Type of file to generate")
    filename: str = Field(None, max_length=100, description="Optional filename (without extension)")

class GenerateDirectRequest(BaseModel):
    content: str = Field(..., min_length=1, description="Content to convert to document (no length limit)")
    file_type: Literal["doc", "pdf", "both"] = Field(default="both", description="Type of file to generate")
    filename: str = Field(None, max_length=100, description="Optional filename (without extension)")

@router.post("/")
async def generate_from_prompt(request: GenerateRequest):
    """
    Generate content using Gemini AI from a prompt and create document files (Background Processing).
    
    - **prompt**: Text prompt for Gemini AI (max 10,000 characters)
    - **file_type**: Choose "doc", "pdf", or "both"
    - **filename**: Optional custom filename (auto-generated if not provided)
    
    Returns immediately with task_id for tracking progress.
    """
    try:
        logger.info(f"Starting background generation for prompt: {request.prompt[:50]}...")
        
        # Generate filename if not provided
        if not request.filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            request.filename = f"ai_generated_{timestamp}"
        
        # Start background task
        from services.background_tasks import background_manager
        task_id = background_manager.start_background_task(
            prompt=request.prompt,
            file_type=request.file_type,
            filename=request.filename
        )
        
        # Return immediate response with mock generated_files structure
        mock_generated_files = []
        if request.file_type in ["doc", "both"]:
            mock_generated_files.append({
                "type": "doc",
                "filename": f"{request.filename}.docx",
                "path": f"generated_files/{request.filename}.docx",
                "size_bytes": 41584,  # Mock size
                "download_url": f"/files/download/{request.filename}.docx"
            })
        
        if request.file_type in ["pdf", "both"]:
            mock_generated_files.append({
                "type": "pdf",
                "filename": f"{request.filename}.pdf",
                "path": f"generated_files/{request.filename}.pdf",
                "size_bytes": 14394,  # Mock size
                "download_url": f"/files/download/{request.filename}.pdf"
            })
        
        return {
            "success": True,
            "message": "Content generation started in background",
            "task_id": task_id,
            "status": "processing",
            "generated_files": mock_generated_files,
            "status_url": f"/generate/status/{task_id}",
            "estimated_completion": "1-2 minutes"
        }
        
    except Exception as e:
        logger.error(f"Error starting background task: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error starting generation: {str(e)}")

@router.post("/direct")
async def generate_from_content(request: GenerateDirectRequest):
    """
    Generate document files directly from provided content (supports long content).
    
    - **content**: Raw content to convert (no length restrictions)
    - **file_type**: Choose "doc", "pdf", or "both"
    - **filename**: Optional custom filename (auto-generated if not provided)
    """
    try:
        logger.info(f"Processing direct content ({len(request.content)} characters)")
        
        # Generate filename if not provided
        if not request.filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            request.filename = f"direct_content_{timestamp}"
        
        # Generate document files
        document_service = DocumentService()
        generated_files = await document_service.create_documents(
            content=request.content,
            filename=request.filename,
            file_type=request.file_type
        )
        
        return {
            "success": True,
            "content_length": len(request.content),
            "generated_files": generated_files,
            "message": f"Successfully generated {len(generated_files)} file(s) from direct content",
            "processing_type": "synchronous"
        }
        
    except Exception as e:
        logger.error(f"Error in generate_from_content: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error generating document: {str(e)}")

@router.get("/status/{task_id}")
async def get_task_status(task_id: str):
    """
    Get the status of a background generation task.
    
    - **task_id**: The task ID returned from the generate endpoint
    """
    try:
        from services.background_tasks import background_manager
        task_status = background_manager.get_task_status(task_id)
        
        if task_status["status"] == "not_found":
            raise HTTPException(status_code=404, detail="Task not found")
        
        return {
            "success": True,
            "task_id": task_id,
            **task_status
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error getting task status: {str(e)}")

@router.get("/tasks")
async def list_all_tasks():
    """
    List all background tasks and their statuses.
    """
    try:
        from services.background_tasks import background_manager
        
        tasks = []
        for task_id, task_info in background_manager.tasks.items():
            tasks.append({
                "task_id": task_id,
                **task_info
            })
        
        # Sort by creation time (newest first)
        tasks.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        
        return {
            "success": True,
            "total_tasks": len(tasks),
            "tasks": tasks
        }
        
    except Exception as e:
        logger.error(f"Error listing tasks: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing tasks: {str(e)}")