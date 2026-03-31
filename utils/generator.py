from groq import Groq
import streamlit as st
from typing import List, Dict
import time

class LegalGenerator:
    def __init__(self):
        """Initialize Groq client"""
        self.client = Groq(api_key=st.secrets["GROQ_API_KEY"])
        
    def generate(self, query: str, context_chunks: List[Dict]) -> str:
        """Generate answer from context"""
        
        # Prepare context
        context_text = self._format_context(context_chunks)
        
        # Create prompt
        prompt = self._create_prompt(query, context_text)
        
        # Track start time
        start_time = time.time()
        
        try:
            # Generate response
            response = self.client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_tokens=1000,  # Reduced for speed
                top_p=0.9
            )
            
            # Calculate generation time
            gen_time = time.time() - start_time
            
            # Add metadata to response
            answer = response.choices[0].message.content
            answer += f"\n\n---\n*⚡ Generated in {gen_time:.1f} seconds*"
            
            return answer
            
        except Exception as e:
            return f"⚠️ Error generating response: {str(e)}\n\nPlease try rephrasing your question."
    
    def _format_context(self, chunks: List[Dict]) -> str:
        """Format context chunks"""
        formatted = []
        for i, chunk in enumerate(chunks, 1):
            formatted.append(f"[Source {i} - {chunk['source']}]\n{chunk['content']}")
        return "\n\n".join(formatted)
    
    def _create_prompt(self, query: str, context: str) -> str:
        """Create optimized prompt"""
        return f"""You are a knowledgeable Ugandan legal assistant. Provide accurate, helpful information based ONLY on the legal context provided.

CONTEXT:
{context}

USER QUESTION:
{query}

INSTRUCTIONS:
1. Answer based solely on the provided context
2. If the answer isn't in the context, say "This information is not available in the provided legal documents"
3. Use clear, simple language
4. Include specific section references when available
5. Structure your answer with bullet points or numbered lists for clarity
6. Be helpful but remind users to consult lawyers for legal advice

ANSWER:
"""
    
    def generate_streaming(self, query: str, context_chunks: List[Dict]):
        """Streaming generation for better UX"""
        context_text = self._format_context(context_chunks)
        prompt = self._create_prompt(query, context_text)
        
        stream = self.client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
            max_tokens=1000,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content