import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer, CrossEncoder
from functools import lru_cache
from typing import List, Dict
import hashlib

class LegalRetriever:
    def __init__(self):
        """Initialize retriever with optimized models"""
        # Load FAISS index and chunks
        self.index = faiss.read_index("data/uganda_legal_index.faiss")
        
        with open("data/uganda_chunks.pkl", "rb") as f:
            self.chunks = pickle.load(f)
        
        # Load models with optimization
        self.embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2",
            device="cuda" if self._has_gpu() else "cpu"
        )
        
        # Quantize for speed
        if not self._has_gpu():
            self.embedding_model = self.embedding_model.half()
        
        self.reranker = CrossEncoder(
            "cross-encoder/ms-marco-MiniLM-L-6-v2",
            max_length=512,
            device="cuda" if self._has_gpu() else "cpu"
        )
        
        # Cache for query embeddings
        self.embedding_cache = {}
    
    def _has_gpu(self):
        """Check if GPU is available"""
        try:
            import torch
            return torch.cuda.is_available()
        except:
            return False
    
    @lru_cache(maxsize=128)
    def _get_query_embedding(self, query: str) -> np.ndarray:
        """Get cached query embedding"""
        query_embedding = self.embedding_model.encode([query], show_progress_bar=False)
        return query_embedding.astype("float32")
    
    def retrieve(self, query: str, top_k: int = 6) -> List[Dict]:
        """Retrieve relevant chunks"""
        # Get embedding (cached)
        query_embedding = self._get_query_embedding(query)
        
        # Search FAISS (faster with GPU if available)
        distances, indices = self.index.search(query_embedding, top_k)
        
        # Return chunks
        return [self.chunks[i] for i in indices[0] if i < len(self.chunks)]
    
    def rerank(self, query: str, retrieved_chunks: List[Dict], top_k: int = 4) -> List[Dict]:
        """Rerank retrieved chunks"""
        if not retrieved_chunks:
            return []
        
        # Prepare pairs for reranking
        pairs = [[query, chunk["content"]] for chunk in retrieved_chunks]
        
        # Get scores
        scores = self.reranker.predict(pairs, show_progress_bar=False)
        
        # Sort by score
        ranked = sorted(zip(retrieved_chunks, scores), key=lambda x: x[1], reverse=True)
        
        # Return top k
        return [r[0] for r in ranked[:top_k]]
    
    def get_chunk_by_id(self, chunk_id: int) -> Dict:
        """Get specific chunk by ID"""
        if 0 <= chunk_id < len(self.chunks):
            return self.chunks[chunk_id]
        return None