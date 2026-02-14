/**
 * PDF to Tagged Word Converter Web App
 * Handles drag-and-drop, file upload, API calls, and downloads
 *
 * Configuration: API runs on separate port (8001) from web server (8000)
 */

// API Configuration
const API_BASE_URL = 'http://localhost:8001';

// DOM Elements
const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const removeBtn = document.getElementById('removeBtn');
const uploadSection = document.getElementById('uploadSection');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const progressDetail = document.getElementById('progressDetail');
const resultSection = document.getElementById('resultSection');
const errorSection = document.getElementById('errorSection');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');
const downloadBtn = document.getElementById('downloadBtn');
const modelSelect = document.getElementById('modelSelect');
const useOllama = document.getElementById('useOllama');

// State
let currentFile = null;
let convertedBlob = null;
let convertedFilename = null;

// Event Listeners
dropZone.addEventListener('click', () => fileInput.click());
dropZone.addEventListener('dragover', handleDragOver);
dropZone.addEventListener('dragleave', handleDragLeave);
dropZone.addEventListener('drop', handleDrop);
fileInput.addEventListener('change', handleFileSelect);
removeBtn.addEventListener('click', removeFile);
retryBtn.addEventListener('click', resetApp);
downloadBtn.addEventListener('click', downloadFile);

// Prevent default drag behaviors on document
document.addEventListener('dragover', (e) => e.preventDefault());
document.addEventListener('drop', (e) => e.preventDefault());

/**
 * Handle drag over event
 */
function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    dropZone.classList.add('drag-over');
}

/**
 * Handle drag leave event
 */
function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    dropZone.classList.remove('drag-over');
}

/**
 * Handle drop event
 */
function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    dropZone.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

/**
 * Handle file input change
 */
function handleFileSelect(e) {
    const files = e.target.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

/**
 * Validate and process selected file
 */
function handleFile(file) {
    // Validate file type
    if (file.type !== 'application/pdf' && !file.name.toLowerCase().endsWith('.pdf')) {
        showError('Please select a valid PDF file.');
        return;
    }
    
    currentFile = file;
    displayFileInfo(file);
    startConversion(file);
}

/**
 * Display file information
 */
function displayFileInfo(file) {
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'block';
}

/**
 * Format file size for display
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

/**
 * Remove selected file
 */
function removeFile(e) {
    e.stopPropagation();
    currentFile = null;
    fileInfo.style.display = 'none';
    fileInput.value = '';
    hideAllSections();
}

/**
 * Start the conversion process
 */
async function startConversion(file) {
    hideAllSections();
    showProgress('Uploading...', 10);
    
    const formData = new FormData();
    formData.append('file', file);
    
    // Get options
    const model = modelSelect.value;
    const useOllamaValue = useOllama.checked;
    
    // Build query parameters
    const params = new URLSearchParams();
    params.append('model_name', model);
    params.append('use_ollama', useOllamaValue);
    
    try {
        updateProgress(25, 'Converting PDF to images...');
        
        const response = await fetch(`${API_BASE_URL}/convert/?${params.toString()}`, {
            method: 'POST',
            body: formData
        });
        
        updateProgress(75, 'Generating alt-text with AI...');
        
        if (!response.ok) {
            const errorText = await response.text();
            throw new Error(errorText || 'Conversion failed');
        }
        
        updateProgress(100, 'Finalizing...');
        
        // Get the blob and filename
        convertedBlob = await response.blob();
        const contentDisposition = response.headers.get('content-disposition');
        if (contentDisposition) {
            const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
            convertedFilename = filenameMatch ? filenameMatch[1].replace(/['"]/g, '') : 'converted.docx';
        } else {
            convertedFilename = file.name.replace('.pdf', '.docx');
        }
        
        setTimeout(() => {
            showSuccess();
        }, 500);
        
    } catch (error) {
        console.error('Conversion error:', error);
        showError(error.message || 'Failed to convert PDF. Please try again.');
    }
}

/**
 * Show progress section
 */
function showProgress(text, percent) {
    progressSection.style.display = 'block';
    progressText.textContent = text;
    progressFill.style.width = percent + '%';
}

/**
 * Update progress
 */
function updateProgress(percent, detail) {
    progressFill.style.width = percent + '%';
    if (detail) {
        progressDetail.textContent = detail;
    }
}

/**
 * Show success section
 */
function showSuccess() {
    progressSection.style.display = 'none';
    resultSection.style.display = 'block';
}

/**
 * Show error section
 */
function showError(message) {
    progressSection.style.display = 'none';
    errorSection.style.display = 'block';
    errorMessage.textContent = message;
}

/**
 * Hide all dynamic sections
 */
function hideAllSections() {
    progressSection.style.display = 'none';
    resultSection.style.display = 'none';
    errorSection.style.display = 'none';
    convertedBlob = null;
    convertedFilename = null;
}

/**
 * Reset the app to initial state
 */
function resetApp() {
    hideAllSections();
    fileInfo.style.display = 'none';
    fileInput.value = '';
    currentFile = null;
}

/**
 * Download the converted file
 */
function downloadFile() {
    if (!convertedBlob) return;
    
    const url = window.URL.createObjectURL(convertedBlob);
    const a = document.createElement('a');
    a.style.display = 'none';
    a.href = url;
    a.download = convertedFilename;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}
