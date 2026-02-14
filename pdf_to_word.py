"""
PDF to Tagged Word Converter

Converts a PDF with scanned image data into a Word document with:
- One image per page
- Alt-text tags on each image (generated using Ollama vision model)
- A text block below each image describing it
"""

import os
import sys
from io import BytesIO
from pathlib import Path

import ollama
from docx import Document
from docx.shared import Inches, Pt
from pdf2image import convert_from_path


# Configuration
MODEL_NAME = "gemma3:4b-it-qat"  # Replace with your actual model name


def generate_alt_text(image_data: bytes, model_name: str = MODEL_NAME) -> str:
    """
    Generate alt-text for an image using Ollama vision model.
    
    Args:
        image_data: Raw bytes of the image
        model_name: Name of the Ollama model to use
        
    Returns:
        Generated alt-text string
    """
    try:
        # Create prompt for descriptive alt-text
        prompt = """Please generate a concise but descriptive alt-text for this image. 
        The alt-text should:
        1. Be clear and descriptive (max 150 characters)
        2. Focus on the main content and purpose
        3. Include any important text or data visible
        4. Be useful for accessibility/screen readers
        
        Provide only the alt-text without additional explanation."""
        
        response = ollama.chat(
            model=model_name,
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [image_data]
            }]
        )
        
        alt_text = response['message']['content'].strip()
        # Clean up the response
        alt_text = alt_text.strip('"\'')
        
        # Ensure reasonable length
        if len(alt_text) > 200:
            alt_text = alt_text[:197] + "..."
        
        return alt_text
        
    except Exception as e:
        print(f"❌ Error generating alt-text: {e}")
        return "Image with generated alt-text unavailable"


def generate_long_description(image_data: bytes, model_name: str = MODEL_NAME) -> str:
    """
    Generate a detailed paragraph description for an image using Ollama vision model.
    
    Args:
        image_data: Raw bytes of the image
        model_name: Name of the Ollama model to use
        
    Returns:
        Generated long description paragraph (4-6 sentences)
    """
    try:
        prompt = """Please provide a detailed description of this image in 4 to 6 sentences.
        The description should:
        1. Describe the overall scene or composition
        2. Mention key visual elements, objects, or subjects
        3. Include any text, data, or important details visible
        4. Describe colors, layout, or style if relevant
        5. Explain the context or purpose when apparent
        
        Write this as a cohesive paragraph. Do not use bullet points or numbered lists."""
        
        response = ollama.chat(
            model=model_name,
            messages=[{
                'role': 'user',
                'content': prompt,
                'images': [image_data]
            }]
        )
        
        description = response['message']['content'].strip()
        # Clean up the response
        description = description.strip('"\'')
        
        return description
        
    except Exception as e:
        print(f"❌ Error generating long description: {e}")
        return "Detailed image description unavailable."


def pdf_to_tagged_word(
    pdf_path: str, 
    output_dir: str = None, 
    model_name: str = MODEL_NAME,
    use_ollama: bool = True
    ) -> str:
    """
    Convert a PDF to a Word document with images and generated alt-text.
    
    Args:
        pdf_path: Path to the input PDF file
        output_dir: Directory for output (default: same as PDF)
        model_name: Name of the Ollama model to use for alt-text generation
        use_ollama: Whether to use Ollama for alt-text generation (default: True)
        
    Returns:
        Path to the generated Word document
    """
    pdf_path = Path(pdf_path)
    
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF file not found: {pdf_path}")
    
    # Determine output path
    if output_dir is None:
        output_dir = pdf_path.parent
    else:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
    
    output_path = output_dir / f"{pdf_path.stem}.docx"
    
    # Convert PDF pages to images
    print(f"Converting PDF: {pdf_path}")
    images = convert_from_path(pdf_path)
    print(f"Found {len(images)} page(s)")
    
    if use_ollama:
        print(f"Using Ollama model: {model_name}")
    
    # Create a new Word document
    doc = Document()
    
    # Set up document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    # Process each page
    for page_num, image in enumerate(images, 1):
        print(f"Processing page {page_num}...")
        
        # Add page header with page number formatted as Heading 1
        header = doc.add_heading(f"Page {page_num}", level=1)
        
        # Convert PIL image to bytes for Ollama
        img_byte_array = BytesIO()
        image.save(img_byte_array, format='PNG')
        image_data = img_byte_array.getvalue()
        
        # Generate alt-text using Ollama or use placeholder
        if use_ollama:
            print(f"  Generating alt-text for page {page_num}...")
            alt_text = generate_alt_text(image_data, model_name)
            print(f"  Generated: {alt_text}")
        else:
            alt_text = "Example Alt-Text Data"
        
        # Save the image temporarily for Word document
        temp_image_path = f"/tmp/pdf_page_{page_num}.png"
        with open(temp_image_path, 'wb') as f:
            f.write(image_data)
        
        # Add image to document
        paragraph = doc.add_paragraph()
        run = paragraph.add_run()
        inline_shape = run.add_picture(temp_image_path)
        
        # Adjust image size to fit page width (max 6 inches)
        max_width = Inches(6)
        if inline_shape.width > max_width:
            ratio = max_width / inline_shape.width
            inline_shape.width = max_width
            inline_shape.height = int(inline_shape.height * ratio)
        
        # Add alt-text to the image's Alternative Text field
        inline_shape._inline.docPr.set('title', alt_text)
        inline_shape._inline.docPr.set('descr', alt_text)
        # Add long description below image
        if use_ollama:
            print(f"  Generating long description for page {page_num}...")
            long_description = generate_long_description(image_data, model_name)
        else:
            long_description = "This is a detailed placeholder description of the image content."
        
        description = f"Image from page {page_num}: {long_description}"
        desc_paragraph = doc.add_paragraph()
        desc_run = desc_paragraph.add_run(description)
        desc_run.font.size = Pt(11)
        
        # Add spacing between pages (except after last page)
        if page_num < len(images):
            doc.add_paragraph()  # Empty paragraph for spacing
            doc.add_page_break()
        
        # Clean up temporary file
        os.remove(temp_image_path)
    
    # Save the document
    doc.save(output_path)
    print(f"\nWord document saved: {output_path}")
    
    return str(output_path)


def main():
    # Check command line arguments
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        # Default to the example file
        pdf_path = "untagged_input.pdf"
    
    # Check for flags
    use_ollama = True
    if "--no-ollama" in sys.argv:
        use_ollama = False
        print("Ollama alt-text generation disabled. Using placeholder text.")
    
    # Verify file exists
    if not os.path.exists(pdf_path):
        print(f"Error: File not found: {pdf_path}")
        print(f"Usage: python main.py <pdf_file> [--no-ollama]")
        sys.exit(1)
    
    # Convert the PDF
    try:
        output_path = pdf_to_tagged_word(pdf_path, use_ollama=use_ollama)
        print(f"\nConversion complete!")
        print(f"Output: {output_path}")
    except Exception as e:
        print(f"Error during conversion: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
