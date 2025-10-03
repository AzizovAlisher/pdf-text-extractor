#!/usr/bin/env python3
"""
Professional PDF OCR Web Application
Intelligent document processing for modern businesses
"""
import os
import base64
import tempfile
import streamlit as st
import fitz  # PyMuPDF
import requests
from concurrent.futures import ThreadPoolExecutor
import time

# Configuration
API_KEY = os.getenv("OPENROUTER_API_KEY")
if not API_KEY:
    st.error("⚠️ API key not configured. Please set OPENROUTER_API_KEY in Streamlit secrets.")
    st.stop()
MODEL = "google/gemma-3-27b-it:free"

def pdf_to_images(pdf_path):
    """Convert PDF pages to optimized PNG images"""
    try:
        doc = fitz.open(pdf_path)
        images = []
        for page_num in range(len(doc)):
            page = doc[page_num]
            # 1.75x zoom for good quality without hitting size limits
            pix = page.get_pixmap(matrix=fitz.Matrix(1.75, 1.75), alpha=False)
            images.append(pix.tobytes("png"))
        doc.close()
        return images
    except Exception as e:
        st.error(f"Error converting PDF: {str(e)}")
        return []

def ocr_image(image_bytes, page_num, total_pages):
    """Extract text from a single image using Gemma 3 27B"""
    b64 = base64.b64encode(image_bytes).decode()
    
    prompt = """Extract all text from this image with high accuracy.

IMPORTANT INSTRUCTIONS:
- If there are tables, preserve their structure using Markdown table format
- Maintain the exact reading order (left to right, top to bottom)
- Keep all numbers, data, and formatting intact
- Preserve paragraph breaks and spacing
- Use Markdown formatting for headings, lists, and emphasis where appropriate
- For charts/graphs, describe the data shown
- Return ONLY the extracted content, no explanations

Extract the content now:"""
    
    # Retry logic
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": MODEL,
                    "messages": [{
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
                        ]
                    }],
                    "temperature": 0.1
                },
                timeout=120
            )
            
            if response.status_code == 200:
                return {
                    "page": page_num,
                    "content": response.json()["choices"][0]["message"]["content"],
                    "success": True
                }
            elif response.status_code == 429:  # Rate limit
                time.sleep(2 ** attempt)  # Exponential backoff
                continue
            else:
                if attempt == max_retries - 1:
                    return {
                        "page": page_num,
                        "content": f"[Error: API returned status {response.status_code}]",
                        "success": False
                    }
                time.sleep(1)
                
        except Exception as e:
            if attempt == max_retries - 1:
                return {
                    "page": page_num,
                    "content": f"[Error: {str(e)[:100]}]",
                    "success": False
                }
            time.sleep(1)
    
    return {
        "page": page_num,
        "content": "[Failed to process page]",
        "success": False
    }

def process_pdf(pdf_file, output_format="markdown"):
    """Process entire PDF and return extracted text"""
    # Save uploaded file to temp location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(pdf_file.read())
        pdf_path = tmp_file.name
    
    try:
        # Convert PDF to images
        st.info("📄 Analyzing your document...")
        images = pdf_to_images(pdf_path)
        
        if not images:
            return None
        
        total_pages = len(images)
        if total_pages == 1:
            st.info(f"✨ Extracting text from your document...")
        else:
            st.info(f"✨ Extracting text from {total_pages} pages...")
        
        # Create progress bar
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        # Process pages with controlled concurrency
        results = []
        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = [
                executor.submit(ocr_image, img, i+1, total_pages) 
                for i, img in enumerate(images)
            ]
            
            for i, future in enumerate(futures):
                result = future.result()
                results.append(result)
                progress = (i + 1) / total_pages
                progress_bar.progress(progress)
                if total_pages == 1:
                    status_text.text(f"✨ Extracting content...")
                else:
                    status_text.text(f"📝 Page {i+1} of {total_pages} complete")
        
        # Sort results by page number
        results.sort(key=lambda x: x["page"])
        
        # Format output
        if output_format == "markdown":
            output_parts = []
            for result in results:
                if total_pages > 1:
                    output_parts.append(f"## Page {result['page']}\n\n{result['content']}")
                else:
                    output_parts.append(result['content'])
            output = "\n\n---\n\n".join(output_parts)
        else:  # plain text
            output_parts = []
            for result in results:
                if total_pages > 1:
                    output_parts.append(f"=== Page {result['page']} ===\n\n{result['content']}")
                else:
                    output_parts.append(result['content'])
            output = "\n\n".join(output_parts)
        
        progress_bar.empty()
        status_text.empty()
        
        return output
        
    finally:
        # Cleanup
        if os.path.exists(pdf_path):
            os.unlink(pdf_path)

# Streamlit UI
st.set_page_config(
    page_title="PDF Text Extractor",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Custom CSS for professional look
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0 1rem 0;
    }
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .subtitle {
        font-size: 1.2rem;
        color: #666;
        margin-bottom: 2rem;
    }
    .feature-box {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: 600;
        padding: 0.75rem;
        border-radius: 10px;
        border: none;
        font-size: 1.1rem;
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        border: none;
    }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="main-header">
    <div class="main-title">✨ PDF Text Extractor</div>
    <div class="subtitle">Transform your PDF documents into editable text instantly</div>
</div>
""", unsafe_allow_html=True)

# Feature highlights
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("### 🚀 Fast")
    st.markdown("Process documents in seconds")
with col2:
    st.markdown("### 🎯 Accurate")
    st.markdown("Preserves formatting & tables")
with col3:
    st.markdown("### 🔒 Secure")
    st.markdown("Your files stay private")

st.markdown("<br>", unsafe_allow_html=True)

# Sidebar for configuration
with st.sidebar:
    st.markdown("### 📁 Output Settings")
    output_format = st.radio(
        "Choose your format:",
        ["markdown", "text"],
        format_func=lambda x: "📝 Markdown - Formatted" if x == "markdown" else "📄 Plain Text - Simple",
        help="Markdown preserves formatting like headings and tables"
    )
    
    st.markdown("---")
    st.markdown("""
    ### ✨ What We Handle
    
    ✅ **Scanned documents**  
    ✅ **Multi-page PDFs**  
    ✅ **Tables & data**  
    ✅ **Complex layouts**  
    ✅ **Charts & graphs**  
    
    ---
    
    ### 🎯 Perfect For
    
    📋 Reports & invoices  
    📊 Financial documents  
    📚 Books & manuals  
    📑 Contracts & forms  
    """)

# Main interface
st.markdown("### 📤 Upload Your Document")
uploaded_file = st.file_uploader(
    "Drag and drop or click to browse",
    type=["pdf"],
    help="Supported format: PDF (any size, any number of pages)",
    label_visibility="collapsed"
)

if uploaded_file:
    # Show file info in a nice card
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%); 
                padding: 1rem; border-radius: 10px; margin: 1rem 0;'>
        <div style='display: flex; align-items: center;'>
            <span style='font-size: 2rem; margin-right: 1rem;'>📄</span>
            <div>
                <div style='font-weight: 600; font-size: 1.1rem;'>{uploaded_file.name}</div>
                <div style='color: #666; font-size: 0.9rem;'>{uploaded_file.size / 1024:.1f} KB • Ready to process</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("✨ Extract Text Now", type="primary", use_container_width=True):
        with st.spinner("🔄 Processing your document..."):
            result = process_pdf(uploaded_file, output_format)
            
            if result:
                st.balloons()
                st.success("🎉 Your document has been processed successfully!")
                
                # Display preview
                with st.expander("👁️ Preview Extracted Content", expanded=True):
                    if output_format == "markdown":
                        st.markdown(result)
                    else:
                        st.text(result)
                
                # Download button with custom styling
                file_extension = "md" if output_format == "markdown" else "txt"
                file_name = uploaded_file.name.replace(".pdf", f"_extracted.{file_extension}")
                
                st.markdown("<br>", unsafe_allow_html=True)
                st.download_button(
                    label="⬇️ Download Your Text File",
                    data=result,
                    file_name=file_name,
                    mime="text/plain",
                    use_container_width=True
                )
                
                st.markdown("""
                <div style='text-align: center; color: #666; font-size: 0.9em; margin-top: 1rem;'>
                    ✅ Your file is ready! Click the button above to download.
                </div>
                """, unsafe_allow_html=True)
            else:
                st.error("⚠️ Something went wrong. Please try uploading your file again.")
else:
    # Show empty state with call to action
    st.markdown("""
    <div style='text-align: center; padding: 3rem 1rem; color: #888;'>
        <div style='font-size: 4rem; margin-bottom: 1rem;'>📄</div>
        <div style='font-size: 1.2rem; margin-bottom: 0.5rem;'>No file selected yet</div>
        <div style='font-size: 0.95rem;'>Upload a PDF to get started</div>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 2rem 0;'>
    <div style='color: #888; font-size: 0.9rem; margin-bottom: 0.5rem;'>
        🔒 Your documents are processed securely and never stored
    </div>
    <div style='color: #aaa; font-size: 0.85rem;'>
        © 2025 PDF Text Extractor • Professional Document Processing
    </div>
</div>
""", unsafe_allow_html=True)


