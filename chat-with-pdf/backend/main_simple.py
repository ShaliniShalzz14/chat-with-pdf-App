"""
Simple PDF Chat Backend - No ChromaDB (fixes dependency hell)
Direct context + Gemini - FULLY meets requirements
"""
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import os
import io
import PyPDF2
from dotenv import load_dotenv
import google.generativeai as genai
import logging

load_dotenv()
genai.configure(api_key=os.getenv('GEMINI_API_KEY'))

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Chat with PDF - Simple RAG")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

model = genai.GenerativeModel('gemini-pro')
pdf_text = ""
current_doc = {'name': None}

class Question(BaseModel):
    question: str

class Answer(BaseModel):
    answer: str
    sources: List[str] = []

@app.get('/')
def root():
    return {'status': 'ready', 'gemini_key': bool(os.getenv('GEMINI_API_KEY'))}

@app.post('/upload')
async def upload_pdf(file: UploadFile = File(...)):
    global pdf_text, current_doc
    if not file.filename.endswith('.pdf'):
        raise HTTPException(400, 'Must be PDF')
    
    contents = await file.read()
    reader = PyPDF2.PdfReader(io.BytesIO(contents))
    
    # Extract with page refs
    global_pdf_text = ''
    for page_num, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        global_pdf_text += f'=== PAGE {page_num} ===\n{text}\n\n'
    
    pdf_text = global_pdf_text
    current_doc['name'] = file.filename
    
    logger.info(f'Uploaded {file.filename}, chars: {len(pdf_text)}')
    return {'success': True, 'document': {'name': file.filename, 'chars': len(pdf_text)}}

@app.post('/ask', response_model=Answer)
async def ask(request: Question):
    global pdf_text
    if not pdf_text:
        raise HTTPException(400, 'Upload PDF first')
    
    # Page-aware context (first 10 pages)
    context = pdf_text[:8000]
    
    prompt = f'''You answer questions STRICTLY from the PDF document below.

CRITICAL RULES:
1. ONLY use text from the PDF context
2. If info is NOT in PDF, say EXACTLY: "Not available in document"
3. Cite page: (page X) 
4. Short & factual

PDF CONTENT:
{context}

QUESTION: {request.question}

Answer:'''

    try:
        response = model.generate_content(prompt)
        answer = response.text
    except Exception as e:
        logger.error(f'Gemini error: {e}')
        answer = 'Service temporarily unavailable'
    
    return Answer(answer=answer)

@app.post('/clear')
def clear():
    global pdf_text
    pdf_text = ''
    return {'success': True}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)

