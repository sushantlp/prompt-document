# FastAPI Document Generator

A FastAPI application that uses Google's Gemini AI to generate content and create DOC/PDF files.

## Features

- Generate content using Gemini AI from prompts
- Create DOC and PDF files from generated or provided content
- Download generated files
- List all generated files
- Docker containerized application

## Setup

1. **Clone and setup environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

2. **Get Gemini API Key:**
   - Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Add it to your `.env` file

3. **Run with Docker:**
   ```bash
   docker-compose up --build
   ```

4. **Or run locally:**
   ```bash
   pip install -r requirements.txt
   export GEMINI_API_KEY=your_api_key_here
   uvicorn main:app --reload
   ```

## API Endpoints

### 1. Generate from Prompt
**POST** `/generate/`

Generate content using Gemini AI and create document files.

```json
{
  "prompt": "Write a technical blog post about FastAPI",
  "file_type": "both",  // "doc", "pdf", or "both"
  "filename": "my_document"  // optional
}
```

### 2. Generate from Content (Long Content Support)
**POST** `/generate/direct`

Create document files directly from provided content. Supports very long content without truncation.

```json
{
  "content": "Your very long content here... (no length restrictions)",
  "file_type": "both",  // "doc", "pdf", or "both"
  "filename": "my_document"  // optional
}
```

### 3. Download File
**GET** `/files/download/{filename}`

Download a generated file.

### 4. List Files
**GET** `/files/list`

List all generated files with metadata.

### 5. Delete File
**DELETE** `/files/delete/{filename}`

Delete a generated file.

### 6. Health Check
**GET** `/health`

Check API health and configuration status.

## Example Usage

```bash
# Generate from prompt
curl -X POST "http://localhost:8000/generate/" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Write a comprehensive guide about Docker containers with examples",
    "file_type": "both",
    "filename": "docker_guide"
  }'

# Generate from long content (no truncation)
curl -X POST "http://localhost:8000/generate/direct" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "This is my very long document content that can be thousands of words without any truncation issues...",
    "file_type": "pdf"
  }'

# List all files
curl "http://localhost:8000/files/list"

# Download file
curl -O "http://localhost:8000/files/download/docker_guide.pdf"

# Check health
curl "http://localhost:8000/health"
```

## API Documentation

Once running, visit:
- API docs: http://localhost:8000/docs
- Alternative docs: http://localhost:8000/redoc

## File Storage

Generated files are stored in the `generated_files/` directory and are accessible via the download endpoint.
## 
Project Structure

```
├── main.py                 # FastAPI application entry point
├── routes/                 # API route handlers
│   ├── __init__.py
│   ├── generate.py         # Content generation endpoints
│   └── files.py           # File management endpoints
├── services/              # Business logic services
│   ├── __init__.py
│   ├── gemini_service.py  # Gemini AI integration
│   └── document_service.py # Document creation service
├── utils/                 # Utility functions
│   ├── __init__.py
│   └── document_generators.py # DOC/PDF generation
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
└── .env.example         # Environment variables template
```

## Key Features

- **Modular Architecture**: Separated routes, services, and utilities
- **Long Content Support**: No truncation for large text content
- **Enhanced Document Formatting**: Better styling for DOC and PDF files
- **Comprehensive Error Handling**: Detailed error messages and logging
- **File Management**: List, download, and delete generated files
- **Health Monitoring**: Health check endpoint for monitoring
- **CORS Support**: Cross-origin requests enabled