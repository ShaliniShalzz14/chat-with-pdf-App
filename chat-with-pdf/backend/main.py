"""
FastAPI Backend for Chat with PDF - FULL RAG VERSION
Upload PDF → Extract → Chunk → Embed → Grounded Q&A with sources
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import os
from dotenv import load_dotenv
import logging

from pdf_processor import PDFProcessor
from qa_engine import QAEngine

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Chat with PDF",
    description="AI-powered document Q&A - No hallucinations, sources included",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pdf_processor = PDFProcessor(
    chunk_size=int(os.getenv("CHUNK_SIZE", 1000)),
    chunk_overlap=int(os.getenv("CHUNK_OVERLAP", 200))
)

qa_engine = QAEngine(
    model=os.getenv("GEMINI_MODEL", "gemini-1.5-flash"),
    temperature=0.1  # Very low for factual
)

current_document = {"name": None, "pages": 0, "chunks": 0}

class QuestionRequest(BaseModel):
    question: str

class AnswerResponse(BaseModel):
    answer: str
    sources: List[dict] = []
    document_info: Optional[dict] = None

@app.get("/")
async def root():
    return {"status": "ok", "message": "Chat with PDF ready"}

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    try:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail="File must be PDF")
        
        contents = await file.read()
        
        is_valid, error_msg = pdf_processor.validate_pdf(contents)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        pages_text = pdf_processor.extract_text_with_pages(contents)
        if not pages_text:
            raise HTTPException(status_code=400, detail="No text extracted")
        
        chunks = pdf_processor.chunk_text(pages_text)
        qa_engine.load_document(chunks, file.filename)
        
        current_document["name"] = file.filename
        current_document["pages"] = len(pages_text)
        current_document["chunks"] = len(chunks)
        
        return {
            "success": True,
            "document": current_document.copy()
        }
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ask", response_model=AnswerResponse)
async def ask_question(request: QuestionRequest):
    try:
        if not current_document["name"]:
            raise HTTPException(status_code=400, detail="Upload PDF first")
        
        result = qa_engine.answer_question(request.question)
        
        return AnswerResponse(
            answer=result["answer"],
            sources=result["sources"],
            document_info=current_document.copy()
        )
    except Exception as e:
        logger.error(f"Q&A error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/clear")
async def clear():
    qa_engine.clear_document()
    current_document["name"] = None
    return {"success": True}

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "gemini_key": bool(os.getenv("GEMINI_API_KEY")),
        "doc_loaded": bool(current_document["name"])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

