"""
Text Extractor Module
Extracts text content from PDF, DOCX, and TXT files
"""

import os
import re
from typing import Optional, Dict
import PyPDF2
import pdfplumber
from docx import Document


class TextExtractor:
    """
    Handles text extraction from various resume file formats
    """
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt']
    
    def extract(self, file_path: str) -> Dict[str, any]:
        """
        Extract text from a resume file
        
        Args:
            file_path: Path to the resume file
            
        Returns:
            Dictionary containing:
                - text: Extracted text
                - word_count: Number of words
                - file_type: Type of file
                - success: Boolean indicating success
                - error: Error message if any
        """
        result = {
            'text': '',
            'word_count': 0,
            'file_type': '',
            'success': False,
            'error': None
        }
        
        # Validate file exists
        if not os.path.exists(file_path):
            result['error'] = f"File not found: {file_path}"
            return result
        
        # Get file extension
        _, ext = os.path.splitext(file_path)
        ext = ext.lower()
        result['file_type'] = ext
        
        # Check if format is supported
        if ext not in self.supported_formats:
            result['error'] = f"Unsupported file format: {ext}. Supported: {self.supported_formats}"
            return result
        
        try:
            # Extract based on file type
            if ext == '.pdf':
                text = self._extract_from_pdf(file_path)
            elif ext == '.docx':
                text = self._extract_from_docx(file_path)
            elif ext == '.txt':
                text = self._extract_from_txt(file_path)
            else:
                result['error'] = f"Unsupported format: {ext}"
                return result
            
            # Clean and process text
            text = self._clean_text(text)
            
            result['text'] = text
            result['word_count'] = len(text.split())
            result['success'] = True
            
            print(f"✓ Successfully extracted {result['word_count']} words from {ext} file")
            
        except Exception as e:
            result['error'] = f"Extraction error: {str(e)}"
            print(f"✗ Error extracting text: {str(e)}")
        
        return result
    
    def _extract_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        
        # Try pdfplumber first (better for formatted documents)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if text.strip():
                return text
        except Exception as e:
            print(f"pdfplumber failed, trying PyPDF2: {str(e)}")
        
        # Fallback to PyPDF2
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            raise Exception(f"Both PDF extraction methods failed: {str(e)}")
        
        return text
    
    def _extract_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        doc = Document(file_path)
        text = []
        
        # Extract from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text.append(paragraph.text)
        
        # Extract from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text.append(cell.text)
        
        return "\n".join(text)
    
    def _extract_from_txt(self, file_path: str) -> str:
        """Extract text from TXT file"""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
            return file.read()
    
    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text
        - Remove excessive whitespace
        - Normalize line breaks
        - Remove special characters (but keep essential punctuation)
        """
        if not text:
            return ""
        
        # Replace multiple newlines with double newline
        text = re.sub(r'\n{3,}', '\n\n', text)
        
        # Replace multiple spaces with single space
        text = re.sub(r' {2,}', ' ', text)
        
        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)
        
        # Remove non-printable characters but keep newlines and tabs
        text = ''.join(char for char in text if char.isprintable() or char in '\n\t')
        
        return text.strip()
    
    def extract_from_uploaded_file(self, uploaded_file) -> Dict[str, any]:
        """
        Extract text from Streamlit uploaded file object
        
        Args:
            uploaded_file: Streamlit UploadedFile object
            
        Returns:
            Same format as extract() method
        """
        result = {
            'text': '',
            'word_count': 0,
            'file_type': '',
            'success': False,
            'error': None
        }
        
        try:
            # Get file extension
            file_name = uploaded_file.name
            _, ext = os.path.splitext(file_name)
            ext = ext.lower()
            result['file_type'] = ext
            
            # Read file bytes
            file_bytes = uploaded_file.read()
            
            # Save temporarily to extract
            temp_path = f"temp_resume{ext}"
            with open(temp_path, 'wb') as f:
                f.write(file_bytes)
            
            # Extract text
            result = self.extract(temp_path)
            
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
        except Exception as e:
            result['error'] = f"Upload extraction error: {str(e)}"
            print(f"✗ Error: {str(e)}")
        
        return result


# Test function
def test_extractor():
    """Test the text extractor with sample files"""
    extractor = TextExtractor()
    
    print("=== Testing Text Extractor ===\n")
    
    # Test with a sample text
    test_text = """
    John Doe
    Software Engineer
    john.doe@email.com | (123) 456-7890
    
    EXPERIENCE
    Senior Developer at Tech Corp
    - Developed microservices using Python and FastAPI
    - Led a team of 5 developers
    
    EDUCATION
    BS Computer Science, University XYZ
    """
    
    # Save as temp file
    with open('test_resume.txt', 'w') as f:
        f.write(test_text)
    
    # Extract
    result = extractor.extract('test_resume.txt')
    
    if result['success']:
        print(f"✓ Extraction successful!")
        print(f"  Words: {result['word_count']}")
        print(f"  File type: {result['file_type']}")
        print(f"\n  First 200 characters:")
        print(f"  {result['text'][:200]}...")
    else:
        print(f"✗ Extraction failed: {result['error']}")
    
    # Clean up
    os.remove('test_resume.txt')


if __name__ == "__main__":
    test_extractor()