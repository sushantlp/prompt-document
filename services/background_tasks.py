import asyncio
import logging
from typing import Dict, Any
from datetime import datetime
import json
from pathlib import Path

from services.gemini_service import GeminiService
from services.document_service import DocumentService

logger = logging.getLogger(__name__)

class BackgroundTaskManager:
    def __init__(self):
        self.tasks = {}  # Store task status and results
        self.generated_files_dir = Path("generated_files")
        self.generated_files_dir.mkdir(exist_ok=True)
    
    def create_task_id(self) -> str:
        """Generate a unique task ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        return f"task_{timestamp}"
    
    def get_task_status(self, task_id: str) -> Dict[str, Any]:
        """Get the status of a background task"""
        return self.tasks.get(task_id, {"status": "not_found"})
    
    async def generate_content_background(self, task_id: str, prompt: str, file_type: str, filename: str):
        """Background task for content generation"""
        try:
            # Update task status to processing
            self.tasks[task_id] = {
                "status": "processing",
                "message": "Generating content with AI...",
                "created_at": datetime.now().isoformat(),
                "progress": 25
            }
            
            # Generate content using Gemini AI
            gemini_service = GeminiService()
            content = await gemini_service.generate_content(prompt)
            
            if not content:
                self.tasks[task_id] = {
                    "status": "failed",
                    "message": "Failed to generate content from Gemini AI",
                    "created_at": self.tasks[task_id]["created_at"],
                    "completed_at": datetime.now().isoformat()
                }
                return
            
            # Update progress
            self.tasks[task_id].update({
                "status": "processing",
                "message": "Creating document files...",
                "progress": 75
            })
            
            # Generate document files
            document_service = DocumentService()
            generated_files = await document_service.create_documents(
                content=content,
                filename=filename,
                file_type=file_type
            )
            
            # Task completed successfully
            self.tasks[task_id] = {
                "status": "completed",
                "message": f"Successfully generated {len(generated_files)} file(s)",
                "content": content,
                "content_length": len(content),
                "generated_files": generated_files,
                "created_at": self.tasks[task_id]["created_at"],
                "completed_at": datetime.now().isoformat(),
                "progress": 100
            }
            
            logger.info(f"Background task {task_id} completed successfully")
            
        except Exception as e:
            logger.error(f"Background task {task_id} failed: {str(e)}")
            self.tasks[task_id] = {
                "status": "failed",
                "message": f"Error: {str(e)}",
                "created_at": self.tasks[task_id].get("created_at", datetime.now().isoformat()),
                "completed_at": datetime.now().isoformat(),
                "error": str(e)
            }
    
    def start_background_task(self, prompt: str, file_type: str, filename: str) -> str:
        """Start a background content generation task"""
        task_id = self.create_task_id()
        
        # Initialize task status
        self.tasks[task_id] = {
            "status": "queued",
            "message": "Task queued for processing",
            "created_at": datetime.now().isoformat(),
            "progress": 0
        }
        
        # Start the background task
        asyncio.create_task(self.generate_content_background(task_id, prompt, file_type, filename))
        
        logger.info(f"Started background task {task_id}")
        return task_id

# Global instance
background_manager = BackgroundTaskManager()