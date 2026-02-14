"""
PDF to Tagged Word Converter - Web Server

Standalone web frontend server using FastAPI to serve static files.
This server only handles the web interface and proxies API calls to the API server.

Port: 8000
API Server: http://localhost:8001
"""

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
import uvicorn


app = FastAPI(
    title="PDF to Tagged Word Converter - Web",
    description="Web interface for the PDF to Tagged Word Converter",
    version="1.1.0"
)

# Serve static files (CSS, JS) from current directory
# Using custom directory mounting for better control
app.mount("/static", StaticFiles(directory=".", html=False), name="static")


@app.get("/", response_class=HTMLResponse)
async def web_interface():
    """Serve the main web interface HTML."""
    index_path = Path("index.html")
    if not index_path.exists():
        raise HTTPException(status_code=404, detail="Web interface not found")
    
    with open(index_path, "r") as f:
        content = f.read()
    return HTMLResponse(content=content)


@app.get("/health/")
async def health_check():
    """Check web server health status."""
    return {
        "status": "healthy",
        "service": "pdf-to-word-converter-web",
        "version": "1.1.0"
    }


if __name__ == "__main__":
    print("="*70)
    print("🌐 PDF to Tagged Word Converter - Web Server")
    print("="*70)
    print()
    print("🌐 Web Interface:   http://localhost:8000")
    print("📚 API Endpoint:    http://localhost:8001 (separate service)")
    print()
    print("⚡ Press Ctrl+C to stop the server")
    print("="*70)
    print()
    uvicorn.run(app, host="0.0.0.0", port=8000)
