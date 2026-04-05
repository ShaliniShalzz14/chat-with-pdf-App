"""
FastAPI Backend for Chat with PDF
Main application server
"""
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv
import logging

from pdf_processor import PDFProcessor
from qa_engine import QAEngine

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Chat with PDF",
    description="AI-powered document Q&A system",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
pdf_processor = PDFProcessor(
    chunk_size=int(os.getenv("CHUNK_SIZE", 1000)),
    chunk_overlap=int(os.getenv("CHUNK_OVERLAP", 200))
)

qa_engine = QAEngine(
    api_key=os.getenv("GEMINI_API_KEY", os.getenv("OPENAI_API_KEY")),
"gemini-1.5-flash"
    temperature=0.2
)

# Store current document info
current_document = {
    "name": None,
    "pages": 0,
    "chunks": 0
}


# Request/Response Models
class QuestionRequest(BaseModel):
    """Question request model"""
    question: str


class AnswerResponse(BaseModel):
    """Answer response model"""
    answer: str
    sources: List[dict] = []
    document_info: Optional[dict] = None


class DocumentInfo(BaseModel):
    """Document information"""
    name: str
    pages: int
    chunks: int


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Chat with PDF API is running",
        "version": "1.0.0"
    }


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    """
    Upload a PDF file
    Validates and processes the PDF for Q&A
    
    Returns:
        Document info: name, pages, chunks
    """
    try:
        # Validate file type
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be a PDF")
        
        # Read file content
        contents = await file.read()
        
        # Validate PDF
        is_valid, error_msg = pdf_processor.validate_pdf(contents)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Extract text with page numbers
        logger.info(f"Extracting text from {file.filename}")
        pages_text = pdf_processor.extract_text_with_pages(contents)
        
        if not pages_text:
            raise HTTPException(status_code=400, detail="Could not extract text from PDF")
        
        # Chunk the text
        logger.info("Chunking text")
        chunks = pdf_processor.chunk_text(pages_text)
        
        # Load into QA engine
        logger.info("Loading document into QA engine")
        qa_engine.load_document(chunks, file.filename)
        
        # Update document info
        current_document["name"] = file.filename
        current_document["pages"] = len(pages_text)
        current_document["chunks"] = len(chunks)
        
        logger.info(f"Successfully loaded {file.filename}: {len(pages_text)} pages, {len(chunks)} chunks")
        
        return {
            "success": True,
            "message": f"PDF '{file.filename}' uploaded successfully",
            "document": {
                "name": file.filename,
                "pages": len(pages_text),
                "chunks": len(chunks)
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading PDF: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing PDF: {str(e)}")


@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question about the uploaded PDF
    
    Returns:
        Answer grounded in the document with sources
    """
    try:
        if not current_document["name"]:
            raise HTTPException(status_code=400, detail="No PDF uploaded. Please upload a PDF first.")
        
        if not request.question or not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        logger.info(f"Processing question: {request.question[:50]}...")
        
        # Get answer from QA engine
        result = qa_engine.answer_question(request.question)
        
        return AnswerResponse(
            answer=result["answer"],
            sources=result["sources"],
            document_info=current_document.copy()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error answering question: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/document")
async def get_document_info():
    """Get information about current document"""
    if not current_document["name"]:
        return {
            "loaded": False,
            "message": "No PDF loaded"
        }
    
    return {
        "loaded": True,
        "document": current_document.copy()
    }


@app.post("/clear")
async def clear_document():
    """Clear the current document"""
    try:
        qa_engine.clear_document()
        current_document["name"] = None
        current_document["pages"] = 0
        current_document["chunks"] = 0
        
        return {
            "success": True,
            "message": "Document cleared successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "api_key_configured": bool(os.getenv("OPENAI_API_KEY")),
        "document_loaded": bool(current_document["name"])
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
