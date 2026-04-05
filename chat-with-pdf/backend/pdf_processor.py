"""
PDF Processing Module
Handles PDF extraction, chunking, and embedding
"""
import PyPDF2
from typing import List, Tuple
import io


class PDFProcessor:
    """Process PDF files and extract text with page references"""
    
    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize PDF processor
        Args:
            chunk_size: Number of characters per chunk
            chunk_overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
    
    def extract_text_with_pages(self, pdf_file) -> List[Tuple[str, int]]:
        """
        Extract text from PDF with page numbers
        Args:
            pdf_file: File object or bytes
        Returns:
            List of tuples (text, page_number)
        """
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file))
        pages_text = []
        
        for page_num, page in enumerate(pdf_reader.pages, 1):
            text = page.extract_text()
            if text.strip():
                pages_text.append((text, page_num))
        
        return pages_text
    
    def chunk_text(self, pages_text: List[Tuple[str, int]]) -> List[dict]:
        """
        Split text into chunks with page references
        Args:
            pages_text: List of (text, page_number) tuples
        Returns:
            List of chunks with metadata
        """
        chunks = []
        
        for text, page_num in pages_text:
            # Chunk the text for this page
            text_chunks = self._split_text(text)
            
            for i, chunk in enumerate(text_chunks):
                chunks.append({
                    "text": chunk,
                    "page": page_num,
                    "chunk_index": i
                })
        
        return chunks
    
    def _split_text(self, text: str) -> List[str]:
        """Split text into chunks with overlap"""
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
        
        return chunks
    
    def validate_pdf(self, pdf_file) -> Tuple[bool, str]:
        """
        Validate if file is a valid PDF
        Args:
            pdf_file: File object or bytes
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(pdf_file))
            if len(pdf_reader.pages) == 0:
                return False, "PDF has no pages"
            return True, ""
        except Exception as e:
            return False, f"Invalid PDF file: {str(e)}"
