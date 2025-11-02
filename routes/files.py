from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/files", tags=["files"])

# Generated files directory
GENERATED_FILES_DIR = Path("generated_files")

@router.get("/download/{filename}")
async def download_file(filename: str):
    """
    Download a generated file by filename.
    
    - **filename**: Name of the file to download (including extension)
    """
    try:
        file_path = GENERATED_FILES_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail=f"File '{filename}' not found")
        
        # Determine media type based on extension
        media_type = "application/octet-stream"
        if filename.endswith('.pdf'):
            media_type = "application/pdf"
        elif filename.endswith('.docx'):
            media_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type=media_type
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading file {filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")

@router.get("/list")
async def list_files():
    """
    List all generated files with metadata.
    
    Returns information about all files in the generated_files directory.
    """
    try:
        files = []
        
        if not GENERATED_FILES_DIR.exists():
            return {"files": [], "total_files": 0}
        
        for file_path in GENERATED_FILES_DIR.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "size_bytes": stat.st_size,
                    "size_mb": round(stat.st_size / (1024 * 1024), 2),
                    "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "extension": file_path.suffix,
                    "download_url": f"/files/download/{file_path.name}"
                })
        
        # Sort by creation time (newest first)
        files.sort(key=lambda x: x["created"], reverse=True)
        
        return {
            "files": files,
            "total_files": len(files),
            "total_size_mb": round(sum(f["size_bytes"] for f in files) / (1024 * 1024), 2)
        }
        
    except Exception as e:
        logger.error(f"Error listing files: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

@router.delete("/delete/{filename}")
async def delete_file(filename: str):
    """
    Delete a generated file by filename.
    
    - **filename**: Name of the file to delete (including extension)
    """
    try:
        file_path = GENERATED_FILES_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail=f"File '{filename}' not found")
        
        file_path.unlink()
        
        return {
            "success": True,
            "message": f"File '{filename}' deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting file {filename}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error deleting file: {str(e)}")