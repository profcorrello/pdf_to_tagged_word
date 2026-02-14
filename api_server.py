"""
PDF to Tagged Word Converter - API Server

Standalone FastAPI backend service for converting PDFs to accessible Word documents.
This API-only server handles all conversion endpoints and runs independently from
the web frontend.

Port: 8001
"""

import os
import tempfile
from io import BytesIO
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from pdf_to_word import pdf_to_tagged_word, MODEL_NAME


app = FastAPI(
    title="PDF to Tagged Word Converter API",
    description="Convert PDFs to accessible Word documents with AI-generated alt-text",
    version="1.1.0"
)

# CORS middleware - allow web app to call API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],  # Web app origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/convert/")
async def convert_pdf(
    file: UploadFile = File(..., description="PDF file to convert"),
    model_name: str = Query(MODEL_NAME, description="Ollama model name for alt-text generation"),
    use_ollama: bool = Query(True, description="Enable Ollama for alt-text generation")
):
    """
    Convert an uploaded PDF to a tagged Word document.
    
    Returns the Word document (.docx) file with:
    - Each PDF page as an image
    - AI-generated alt-text for accessibility
    - Detailed descriptions below each image
    """
    # Validate file type
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    # Create temporary directory for processing
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Save uploaded PDF
        pdf_path = temp_path / file.filename
        try:
            content = await file.read()
            with open(pdf_path, 'wb') as f:
                f.write(content)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error saving uploaded file: {str(e)}")
        
        # Convert PDF to Word
        try:
            output_path = pdf_to_tagged_word(
                pdf_path=str(pdf_path),
                output_dir=str(temp_path),
                model_name=model_name,
                use_ollama=use_ollama
            )
        except FileNotFoundError as e:
            raise HTTPException(status_code=404, detail=str(e))
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Conversion error: {str(e)}")
        
        # Return the Word document
        output_filename = f"{Path(file.filename).stem}.docx"
        return FileResponse(
            path=output_path,
            filename=output_filename,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        )


@app.post("/convert/async/")
async def convert_pdf_async(
    file: UploadFile = File(..., description="PDF file to convert"),
    model_name: str = Query(MODEL_NAME, description="Ollama model name for alt-text generation"),
    use_ollama: bool = Query(True, description="Enable Ollama for alt-text generation")
):
    """
    Convert a PDF to tagged Word document and return job ID for status tracking.
    
    This is an async endpoint that can be used for large PDFs.
    """
    # For now, this is a synchronous implementation
    # In production, you would implement a background task system
    return await convert_pdf(file, model_name, use_ollama)


@app.get("/health/")
async def health_check():
    """Check API health status."""
    return {
        "status": "healthy",
        "service": "pdf-to-word-converter-api",
        "version": "1.1.0"
    }


@app.get("/")
async def api_root():
    """API root with basic information."""
    return {
        "service": "PDF to Tagged Word Converter API",
        "version": "1.1.0",
        "endpoints": {
            "convert": "/convert/ (POST)",
            "health": "/health/ (GET)"
        },
        "documentation": "/docs",
        "cors_enabled": True
    }


if __name__ == "__main__":
    print("="*70)
    print("🚀 PDF to Tagged Word Converter - API Server")
    print("="*70)
    print()
    print("📚 API Endpoint:    http://localhost:8001/convert/")
    print("📖 API Docs:        http://localhost:8001/docs")
    print("💓 Health Check:    http://localhost:8001/health/")
    print()
    print("⚡ Press Ctrl+C to stop the server")
    print("="*70)
    print()
    uvicorn.run(app, host="0.0.0.0", port=8001)
