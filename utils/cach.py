import streamlit as st
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict
import json

class ResponseCache:
    """Simple in-memory cache for responses"""
    
    def __init__(self, ttl_minutes: int = 60):
        self.ttl = timedelta(minutes=ttl_minutes)
        self._initialize_cache()
    
    def _initialize_cache(self):
        """Initialize cache in session state"""
        if "response_cache" not in st.session_state:
            st.session_state.response_cache = {}
        if "cache_timestamps" not in st.session_state:
            st.session_state.cache_timestamps = {}
    
    def _get_key(self, query: str) -> str:
        """Generate cache key from query"""
        normalized = query.lower().strip()
        return hashlib.md5(normalized.encode()).hexdigest()
    
    def get(self, query: str) -> Optional[str]:
        """Get cached response if valid"""
        key = self._get_key(query)
        
        if key in st.session_state.response_cache:
            timestamp = st.session_state.cache_timestamps.get(key)
            if timestamp and datetime.now() - timestamp < self.ttl:
                return st.session_state.response_cache[key]
            else:
                # Remove expired cache
                del st.session_state.response_cache[key]
                del st.session_state.cache_timestamps[key]
        
        return None
    
    def set(self, query: str, response: str):
        """Cache a response"""
        key = self._get_key(query)
        st.session_state.response_cache[key] = response
        st.session_state.cache_timestamps[key] = datetime.now()
    
    def clear_session(self):
        """Clear all cache"""
        st.session_state.response_cache = {}
        st.session_state.cache_timestamps = {}
    
    def get_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            "size": len(st.session_state.response_cache),
            "keys": list(st.session_state.response_cache.keys())
        }