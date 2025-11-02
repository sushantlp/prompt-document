from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_JUSTIFY, TA_CENTER
from pathlib import Path
from datetime import datetime
import re
import logging

logger = logging.getLogger(__name__)

def generate_docx(content: str, filename: str, output_dir: Path) -> Path:
    """Generate a DOCX file from content with enhanced formatting for long content"""
    try:
        doc = Document()
        
        # Add title
        title = doc.add_heading('Generated Document', 0)
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # Add generation timestamp
        timestamp_para = doc.add_paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        timestamp_para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        # Add page break after title
        doc.add_page_break()
        
        # Process content - handle very long content efficiently
        content_lines = content.split('\n')
        current_paragraph = []
        
        for line in content_lines:
            line = line.strip()
            
            if not line:  # Empty line - end current paragraph
                if current_paragraph:
                    paragraph_text = ' '.join(current_paragraph)
                    doc.add_paragraph(paragraph_text)
                    current_paragraph = []
                doc.add_paragraph()  # Add spacing
            elif line.startswith('#'):  # Heading
                # Finish current paragraph first
                if current_paragraph:
                    paragraph_text = ' '.join(current_paragraph)
                    doc.add_paragraph(paragraph_text)
                    current_paragraph = []
                
                # Add heading
                heading_level = min(len(line) - len(line.lstrip('#')), 3)
                heading_text = line.lstrip('#').strip()
                doc.add_heading(heading_text, level=heading_level)
            else:
                current_paragraph.append(line)
        
        # Add final paragraph if exists
        if current_paragraph:
            paragraph_text = ' '.join(current_paragraph)
            doc.add_paragraph(paragraph_text)
        
        # Save the document
        doc_path = output_dir / f"{filename}.docx"
        doc.save(doc_path)
        
        logger.info(f"DOCX file created: {doc_path} (size: {doc_path.stat().st_size} bytes)")
        return doc_path
        
    except Exception as e:
        logger.error(f"Error generating DOCX: {str(e)}")
        raise Exception(f"DOCX generation failed: {str(e)}")

def generate_pdf(content: str, filename: str, output_dir: Path) -> Path:
    """Generate a PDF file from content with enhanced formatting for long content"""
    try:
        pdf_path = output_dir / f"{filename}.pdf"
        
        # Create PDF document with better margins for long content
        doc = SimpleDocTemplate(
            str(pdf_path), 
            pagesize=A4,
            rightMargin=50, 
            leftMargin=50,
            topMargin=50, 
            bottomMargin=50
        )
        
        # Get and customize styles
        styles = getSampleStyleSheet()
        
        # Enhanced styles for better readability
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Title'],
            fontSize=20,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor='#2c3e50'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=15,
            spaceBefore=20,
            textColor='#34495e'
        )
        
        subheading_style = ParagraphStyle(
            'CustomSubHeading',
            parent=styles['Heading2'],
            fontSize=14,
            spaceAfter=12,
            spaceBefore=15,
            textColor='#34495e'
        )
        
        body_style = ParagraphStyle(
            'CustomBody',
            parent=styles['Normal'],
            fontSize=11,
            spaceAfter=8,
            alignment=TA_JUSTIFY,
            leftIndent=0,
            rightIndent=0
        )
        
        # Build story (content)
        story = []
        
        # Add title and metadata
        story.append(Paragraph("Generated Document", title_style))
        story.append(Spacer(1, 20))
        
        timestamp_style = ParagraphStyle(
            'Timestamp',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_CENTER,
            textColor='#7f8c8d'
        )
        story.append(Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", timestamp_style))
        story.append(PageBreak())
        
        # Process content efficiently for long text
        content_lines = content.split('\n')
        current_paragraph = []
        
        for line in content_lines:
            line = line.strip()
            
            if not line:  # Empty line
                if current_paragraph:
                    # Join and add paragraph
                    paragraph_text = ' '.join(current_paragraph)
                    # Escape special characters for ReportLab
                    paragraph_text = paragraph_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    story.append(Paragraph(paragraph_text, body_style))
                    current_paragraph = []
                story.append(Spacer(1, 8))
            elif line.startswith('#'):  # Heading
                # Finish current paragraph first
                if current_paragraph:
                    paragraph_text = ' '.join(current_paragraph)
                    paragraph_text = paragraph_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                    story.append(Paragraph(paragraph_text, body_style))
                    current_paragraph = []
                
                # Determine heading level and add heading
                heading_level = len(line) - len(line.lstrip('#'))
                heading_text = line.lstrip('#').strip()
                heading_text = heading_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                
                if heading_level <= 1:
                    story.append(Paragraph(heading_text, heading_style))
                else:
                    story.append(Paragraph(heading_text, subheading_style))
            else:
                current_paragraph.append(line)
        
        # Add final paragraph if exists
        if current_paragraph:
            paragraph_text = ' '.join(current_paragraph)
            paragraph_text = paragraph_text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            story.append(Paragraph(paragraph_text, body_style))
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"PDF file created: {pdf_path} (size: {pdf_path.stat().st_size} bytes)")
        return pdf_path
        
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}")
        raise Exception(f"PDF generation failed: {str(e)}")