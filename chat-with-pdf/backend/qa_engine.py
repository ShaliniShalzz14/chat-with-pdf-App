"""QA Engine Module - RAG with Sentence Transformers (No ChromaDB needed)
Full RAG functionality: embeddings, cosine similarity, Gemini grounding"""

import google.generativeai as genai
import os
import json
from typing import List, Dict
from dotenv import load_dotenv
import numpy as np
from sentence_transformers import SentenceTransformer

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class QAEngine:
    """
    Production RAG Engine - sentence-transformers + in-memory numpy search
    No external DB, no C++ build - works on all Python versions
    """

    def __init__(self, model="gemini-1.5-flash", temperature=0.2):
        self.model_name = os.getenv("GEMINI_MODEL", model)
        print("Using Gemini model:", self.model_name)
        self.model = genai.GenerativeModel(self.model_name)
        self.temperature = temperature
        
        # In-memory storage
        self.chunks = []
        self.embeddings = np.array([])
        self.embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

    def load_document(self, chunks, document_name="doc"):
        """
        Load & embed chunks
        """
        self.chunks = chunks
        print(f"Embedding {len(chunks)} chunks with all-MiniLM-L6-v2 model...")
        texts = [chunk["text"] for chunk in chunks]
        self.embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        print("Vector store ready")

    def _cosine_sim(self, a, b):
        return np.dot(a, b.T) / (np.linalg.norm(a, axis=1)[:, np.newaxis] * np.linalg.norm(b, axis=1))

    def retrieve_relevant_chunks(self, query, top_k=3):
        if len(self.embeddings) == 0:
            return []
        
        q_emb = self.embedding_model.encode([query])
        sims = self._cosine_sim(q_emb, self.embeddings)[0]
        
        top_idx = np.argsort(sims)[-top_k:][::-1]
        
        return [{
            "text": self.chunks[i]["text"],
            "page": self.chunks[i]["page"],
            "relevance_score": float(sims[i])
        } for i in top_idx]

    def answer_question(self, query, top_k=3):
        chunks = self.retrieve_relevant_chunks(query, top_k)
        
        if not chunks:
            return {"answer": "Not available in document", "sources": []}
        
        context = "\n---\n".join([f"Page {c['page']}: {c['text']}" for c in chunks])
        
        prompt = f"""Answer STRICTLY from document context only.

RULES:
1. ONLY document content
2. Unknown = "Not available in document"
3. Cite (Page X)

CONTEXT:
{context}

Q: {query}"""

        try:
            resp = self.model.generate_content(prompt)
            answer = resp.text.strip()
            
            sources = [{
                "text": c["text"][:200] + "..." if len(c["text"]) > 200 else c["text"],
                "page": c["page"],
                "relevance": round(c["relevance_score"], 3)
            } for c in chunks]
            
            return {"answer": answer, "sources": sources}
        except Exception as e:
            print(f"Gemini API error: {e}")
            return {"answer": "API error", "sources": []}

    def clear_document(self):
        self.chunks = []
        self.embeddings = np.array([])

