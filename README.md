# PDF to Tagged Word Converter

Converts PDF documents with scanned image data into accessible Word documents with AI-generated alt-text and detailed descriptions.

## Features

- **PDF to Word Conversion**: Converts each PDF page into an image embedded in a Word document
- **AI-Powered Alt-Text Generation**: Uses Ollama vision models (default: gemma3:4b-it-qat) to generate concise, accessible alt-text for each image
- **Detailed Descriptions**: Generates comprehensive paragraph descriptions (4-6 sentences) explaining image content
- **Accessibility Focus**: Adds proper alt-text tags to images for screen reader compatibility
- **Configurable**: Supports custom models and optional offline mode
- **REST API**: FastAPI-based HTTP API for programmatic access
- **Web Interface**: Modern, responsive web application with drag-and-drop file upload

## Architecture

This project uses a **split service architecture** where the API and Web App run as separate services:

- **Web Server** (Port 8000): Serves the static web interface
- **API Server** (Port 8001): Handles PDF conversion endpoints

This separation improves performance by:
- Isolating CPU-intensive PDF conversion from the web interface
- Allowing independent scaling of each service
- Preventing web requests from blocking conversion operations
- Enabling CORS for secure cross-origin communication

## Requirements

- Python 3.6+
- Ollama running locally with a vision model installed
- Dependencies: `ollama`, `python-docx`, `pdf2image`, `Pillow`, `fastapi`, `uvicorn`

## Installation

### Basic Installation

```bash
pip install ollama python-docx pdf2image Pillow
```

### API Installation (includes all dependencies)

```bash
pip install ollama python-docx pdf2image Pillow fastapi uvicorn python-multipart
```

Ensure Ollama is installed and running locally with a vision model (default: `gemma3:4b-it-qat`).

## Usage

### Command Line Usage

Convert a PDF file using default settings:

```bash
python pdf_to_word.py document.pdf
```

Disable Ollama (uses placeholder text):

```bash
python pdf_to_word.py document.pdf --no-ollama
```

### REST API Usage

#### Start the API Server (Port 8001)

```bash
# Run the API server only
python api_server.py

# Or with uvicorn directly
uvicorn api_server:app --host 0.0.0.0 --port 8001 --reload

# Run on custom port
uvicorn api_server:app --host 0.0.0.0 --port 8080 --reload
```

The API will be available at `http://localhost:8001` with auto-generated documentation at `http://localhost:8001/docs`.

#### API Endpoints

##### Convert PDF to Word

**POST** `/convert/`

Upload a PDF file and receive a converted Word document.

**Query Parameters:**
- `model_name` (string, optional): Ollama model name for alt-text generation (default: `gemma3:4b-it-qat`)
- `use_ollama` (boolean, optional): Enable Ollama for alt-text generation (default: `true`)

**Example using curl:**

```bash
curl -X POST -F "file=@document.pdf" \
  "http://localhost:8001/convert/" \
  -o output.docx
```

**Example with custom model:**

```bash
curl -X POST -F "file=@document.pdf" \
  "http://localhost:8001/convert/?model_name=llama3.2-vision:11b" \
  -o output.docx
```

**Example without AI (placeholder text):**

```bash
curl -X POST -F "file=@document.pdf" \
  "http://localhost:8001/convert/?use_ollama=false" \
  -o output.docx
```

##### Health Check

**GET** `/health/`

Check API health status.

```bash
curl http://localhost:8001/health/
```

**Response:**
```json
{
  "status": "healthy",
  "service": "pdf-to-word-converter"
}
```

##### API Information

**GET** `/api/`

Get basic API information and available endpoints.

```bash
curl http://localhost:8001/
```

##### Interactive Documentation

**GET** `/docs`

Access the Swagger UI interactive API documentation.

### Web Application

A modern, responsive web interface is included for easy PDF conversion.

#### Web App Features

- **Drag-and-Drop Interface**: Simply drag PDF files onto the upload area
- **AI Model Selection**: Choose between different Ollama vision models
- **Toggle AI Generation**: Enable/disable AI alt-text generation
- **Progress Tracking**: Real-time conversion progress indicator
- **One-Click Download**: Download the converted Word document instantly
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **Modern Light Theme**: Clean, accessible UI with smooth animations

#### Quick Start (Recommended)

The easiest way to run the application:

```bash
# Start both services (API + Web)
python start_servers.py
```

This script will:
- Start the **API Server** on `http://localhost:8001`
- Start the **Web Server** on `http://localhost:8000`
- Automatically open your browser to the web interface
- Handle graceful shutdown when you press Ctrl+C

**Start without opening browser:**
```bash
python start_servers.py --no-browser
```

#### Manual Server Setup

You can start each service independently for development or debugging:

**Start only the API Server:**
```bash
python api_server.py
# Or with uvicorn:
uvicorn api_server:app --host 0.0.0.0 --port 8001 --reload
```

**Start only the Web Server:**
```bash
python web_server.py
# Or with uvicorn:
uvicorn web_server:app --host 0.0.0.0 --port 8000 --reload
```

**Service Endpoints:**
- **Web Interface**: `http://localhost:8000`
- **API Server**: `http://localhost:8001`
- **API Docs**: `http://localhost:8001/docs`

The web application consists of three static files:
- `index.html` - Main web interface
- `styles.css` - Modern, responsive styling
- `app.js` - JavaScript for drag-and-drop and API integration

#### Web App Configuration

The web app connects to the API server on port 8001. To use a different API endpoint, edit `app.js`:

```javascript
// Default API endpoint (split architecture)
const API_BASE_URL = 'http://localhost:8001';

// For production deployment
const API_BASE_URL = 'https://your-api-domain.com';
```

**Note**: CORS is configured in `api_server.py` to allow requests from `http://localhost:8000`. For production, update the `allow_origins` list.

#### Python Client Example

```python
import requests

# Convert PDF (API runs on port 8001)
with open('document.pdf', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8001/convert/', files=files)
    
    if response.status_code == 200:
        with open('output.docx', 'wb') as out:
            out.write(response.content)
        print("Conversion successful!")
    else:
        print(f"Error: {response.text}")
```

## CLI Arguments

### pdf_to_word.py

| Argument | Description |
|----------|-------------|
| `pdf_file` | Path to the input PDF file (default: `untagged_input.pdf`) |
| `--no-ollama` | Disable Ollama alt-text generation, use placeholder text instead |

### API Query Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model_name` | string | `gemma3:4b-it-qat` | Ollama vision model for alt-text generation |
| `use_ollama` | boolean | `true` | Enable/disable AI alt-text generation |

## Output

The tool generates a `.docx` file with:
- One image per page (resized to fit page width)
- Heading 1 formatted page numbers
- Alt-text tags on each image for accessibility
- Detailed text description below each image

## Example Output Structure

```
Page 1
[Image with alt-text: "Financial report showing Q3 revenue chart"]
Image from page 1: This image displays a quarterly financial report...

Page 2
[Image with alt-text: "Bar chart comparing sales by region"]
Image from page 2: The chart illustrates sales performance...
```

## Configuration

Modify these constants in `pdf_to_word.py`:

- `MODEL_NAME`: Default Ollama vision model to use
- Alt-text length limits (default max: 200 characters)
- Page margins and image sizing

## API Response Codes

| Status Code | Description |
|-------------|-------------|
| 200 | Success - Word document returned |
| 400 | Bad Request - Invalid file type (must be PDF) |
| 404 | Not Found - PDF file not found |
| 500 | Internal Server Error - Conversion or processing error |

## Project Structure

```
pdf_to_tagged_word/
├── pdf_to_word.py      # Core conversion logic
├── api_server.py       # API-only FastAPI server (port 8001)
├── web_server.py       # Web-only FastAPI server (port 8000)
├── start_servers.py    # Script to start both services
├── api.py              # Legacy combined server (deprecated)
├── index.html          # Web application interface
├── styles.css          # Web app styles (responsive, modern theme)
├── app.js              # Web app JavaScript functionality
├── README.md           # Documentation
└── requirements.txt    # Python dependencies
```

### Service Architecture

```
┌─────────────────┐      CORS       ┌─────────────────┐
│   Web Server    │◄────────────────►│   API Server    │
│   (Port 8000)   │                  │   (Port 8001)   │
│                 │                  │                 │
│ • index.html    │                  │ • /convert/     │
│ • styles.css    │                  │ • /health/      │
│ • app.js        │                  │ • /docs         │
└─────────────────┘                  └─────────────────┘
       ▲                                      │
       │                                      │
       │         Browser                      │ PDF Processing
       │         (User)                       │ Ollama AI
       │                                      │
       └──────────────────────────────────────┘
```

## License

MIT
