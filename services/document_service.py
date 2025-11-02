from pathlib import Path
from typing import List, Dict, Literal
import logging
from datetime import datetime

from utils.document_generators import generate_docx, generate_pdf

logger = logging.getLogger(__name__)

class DocumentService:
    def __init__(self):
        self.generated_files_dir = Path("generated_files")
        self.generated_files_dir.mkdir(exist_ok=True)
    
    async def create_documents(
        self, 
        content: str, 
        filename: str, 
        file_type: Literal["doc", "pdf", "both"]
    ) -> List[Dict]:
        """
        Create document files from content.
        
        Args:
            content: The text content to convert to documents
            filename: Base filename (without extension)
            file_type: Type of files to generate ("doc", "pdf", or "both")
            
        Returns:
            List of generated file information
        """
        try:
            logger.info(f"Creating documents: type={file_type}, content_length={len(content)}")
            
            generated_files = []
            
            # Generate DOC file
            if file_type in ["doc", "both"]:
                try:
                    doc_path = await self._generate_docx_async(content, filename)
                    generated_files.append({
                        "type": "doc",
                        "filename": doc_path.name,
                        "path": str(doc_path),
                        "size_bytes": doc_path.stat().st_size,
                        "download_url": f"/files/download/{doc_path.name}"
                    })
                    logger.info(f"Successfully created DOC file: {doc_path.name}")
                except Exception as e:
                    logger.error(f"Error creating DOC file: {str(e)}")
                    raise Exception(f"Failed to create DOC file: {str(e)}")
            
            # Generate PDF file
            if file_type in ["pdf", "both"]:
                try:
                    pdf_path = await self._generate_pdf_async(content, filename)
                    generated_files.append({
                        "type": "pdf",
                        "filename": pdf_path.name,
                        "path": str(pdf_path),
                        "size_bytes": pdf_path.stat().st_size,
                        "download_url": f"/files/download/{pdf_path.name}"
                    })
                    logger.info(f"Successfully created PDF file: {pdf_path.name}")
                except Exception as e:
                    logger.error(f"Error creating PDF file: {str(e)}")
                    raise Exception(f"Failed to create PDF file: {str(e)}")
            
            if not generated_files:
                raise Exception("No files were generated")
            
            return generated_files
            
        except Exception as e:
            logger.error(f"Error in create_documents: {str(e)}")
            raise Exception(f"Document creation failed: {str(e)}")
    
    async def _generate_docx_async(self, content: str, filename: str) -> Path:
        """Generate DOCX file asynchronously"""
        return generate_docx(content, filename, self.generated_files_dir)
    
    async def _generate_pdf_async(self, content: str, filename: str) -> Path:
        """Generate PDF file asynchronously"""
        return generate_pdf(content, filename, self.generated_files_dir)
    
    def get_file_info(self, filename: str) -> Dict:
        """Get information about a specific file"""
        file_path = self.generated_files_dir / filename
        
        if not file_path.exists():
            raise FileNotFoundError(f"File {filename} not found")
        
        stat = file_path.stat()
        return {
            "filename": filename,
            "size_bytes": stat.st_size,
            "size_mb": round(stat.st_size / (1024 * 1024), 2),
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "extension": file_path.suffix
        }