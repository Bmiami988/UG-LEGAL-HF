import streamlit as st
import hashlib
import time
from datetime import datetime
from utils.retriever import LegalRetriever
from utils.generator import LegalGenerator
from utils.cache import ResponseCache

# -----------------------------------
# PAGE CONFIG - MUST BE FIRST
# -----------------------------------
st.set_page_config(
    page_title="Uganda Legal AI - Constitutional & Legal Assistant",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -----------------------------------
# LOAD SYSTEM WITH PROGRESS
# -----------------------------------
@st.cache_resource
def load_system():
    """Load all models and indices with progress tracking"""
    progress_bar = st.progress(0, text="Loading legal AI system...")
    
    progress_bar.progress(20, text="Loading retriever...")
    retriever = LegalRetriever()
    
    progress_bar.progress(50, text="Loading generator...")
    generator = LegalGenerator()
    
    progress_bar.progress(80, text="Initializing cache...")
    cache = ResponseCache()
    
    progress_bar.progress(100, text="Ready!")
    time.sleep(0.5)
    progress_bar.empty()
    
    return retriever, generator, cache

# Load everything
retriever, generator, cache = load_system()

# -----------------------------------
# CUSTOM CSS FOR UGANDAN THEME
# -----------------------------------
st.markdown("""
<style>
    /* Import fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    /* Global styles */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Main container */
    .main-container {
        background: rgba(255, 255, 255, 0.95);
        border-radius: 20px;
        padding: 2rem;
        margin: 1rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.1);
    }
    
    /* Header */
    .uganda-header {
        background: linear-gradient(135deg, #0B0F19 0%, #1A1F2E 100%);
        padding: 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        text-align: center;
        border-bottom: 5px solid #FFCD00;
    }
    
    .header-title {
        color: white;
        font-size: 2.5rem;
        font-weight: 700;
        margin-bottom: 0.5rem;
    }
    
    .header-sub {
        color: #FFCD00;
        font-size: 1rem;
    }
    
    /* Chat messages */
    .stChatMessage {
        background: white;
        border-radius: 15px;
        padding: 1rem;
        margin-bottom: 1rem;
        box-shadow: 0 2px 5px rgba(0,0,0,0.05);
    }
    
    /* User message */
    [data-testid="stChatMessage"]:nth-child(odd) {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
    
    /* Assistant message */
    [data-testid="stChatMessage"]:nth-child(even) {
        background: white;
        border-left: 4px solid #FFCD00;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        padding: 1.5rem;
        margin-top: 2rem;
        color: white;
        font-size: 0.9rem;
    }
    
    /* Status indicators */
    .stStatus {
        background: white;
        border-radius: 10px;
        padding: 1rem;
    }
    
    /* Responsive design */
    @media (max-width: 768px) {
        .header-title {
            font-size: 1.5rem;
        }
        .main-container {
            padding: 1rem;
            margin: 0.5rem;
        }
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 10px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
</style>
""", unsafe_allow_html=True)

# -----------------------------------
# HEADER
# -----------------------------------
st.markdown("""
<div class="uganda-header">
    <div class="header-title">
        ⚖️ UGANDA LEGAL AWARENESS AI
    </div>
    <div class="header-sub">
        Grounded in Ugandan Constitution & Legal Framework • Powered by AI
    </div>
</div>
""", unsafe_allow_html=True)

# -----------------------------------
# SIDEBAR WITH INFO
# -----------------------------------
with st.sidebar:
    st.markdown("### 📚 About")
    st.info(
        "This AI assistant provides information based on Ugandan legislation. "
        "Responses are grounded in actual legal documents to ensure accuracy."
    )
    
    st.markdown("### ⚡ Quick Tips")
    st.markdown("""
    - Be specific in your questions
    - Include section numbers if known
    - Ask about specific scenarios
    - Request citations for legal references
    """)
    
    st.markdown("### 📖 Covered Acts")
    st.markdown("""
    - Constitution of Uganda
    - Penal Code Act
    - Marriage Act
    - Land Act
    - Children Act
    - And more...
    """)
    
    st.markdown("### 🔒 Privacy")
    st.caption("Your conversations are not stored permanently. Cache expires after 1 hour.")

# -----------------------------------
# CHAT STATE INITIALIZATION
# -----------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "session_id" not in st.session_state:
    st.session_state.session_id = hashlib.md5(
        str(datetime.now()).encode()
    ).hexdigest()[:8]

# Display welcome message if no messages
if not st.session_state.messages:
    with st.chat_message("assistant"):
        welcome_msg = """
        ### 👋 Welcome to Uganda Legal Awareness AI
        
        I'm here to help you understand Ugandan law. You can ask me about:
        
        * **Constitutional rights** - Your fundamental rights and freedoms
        * **Criminal law** - Offenses, penalties, and procedures
        * **Family law** - Marriage, divorce, child custody
        * **Property law** - Land rights, ownership, tenancy
        * **Labor law** - Employment rights, workplace regulations
        
        **Example questions:**
        - "What are my rights if arrested by police?"
        - "How is property divided in a divorce?"
        - "What are the penalties for theft in Uganda?"
        
        *Remember: I provide legal information, not legal advice. Always consult a qualified lawyer for specific legal matters.*
        """
        st.markdown(welcome_msg)
        st.session_state.messages.append({"role": "assistant", "content": welcome_msg})

# -----------------------------------
# DISPLAY CHAT HISTORY
# -----------------------------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------------
# MAIN CHAT INTERFACE
# -----------------------------------
if prompt := st.chat_input("Ask a question about Ugandan law..."):
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate response with status tracking
    with st.chat_message("assistant"):
        # Check cache first
        cached_response = cache.get(prompt)
        
        if cached_response:
            with st.spinner("Retrieving from cache..."):
                time.sleep(0.3)  # Small delay for UX
                response = cached_response
                st.markdown(response)
                st.caption(f"⚡ Retrieved from cache • Session: {st.session_state.session_id}")
        else:
            # Show processing status
            status_placeholder = st.empty()
            
            with status_placeholder.container():
                status_text = st.text("🔍 Analyzing your question...")
                progress_bar = st.progress(0)
                
                # Step 1: Retrieve
                status_text.text("📚 Searching legal database...")
                progress_bar.progress(25)
                retrieved_chunks = retriever.retrieve(prompt)
                
                # Step 2: Rerank
                status_text.text("🎯 Finding most relevant passages...")
                progress_bar.progress(50)
                reranked_chunks = retriever.rerank(prompt, retrieved_chunks)
                
                # Step 3: Generate
                status_text.text("🧠 Generating legal response...")
                progress_bar.progress(75)
                response = generator.generate(prompt, reranked_chunks)
                
                # Step 4: Complete
                status_text.text("✅ Complete!")
                progress_bar.progress(100)
                
                # Clear status after delay
                time.sleep(0.5)
                status_placeholder.empty()
            
            # Display response
            st.markdown(response)
            
            # Show sources
            with st.expander("📖 View Legal Sources"):
                for i, chunk in enumerate(reranked_chunks[:3], 1):
                    st.markdown(f"**Source {i}:** `{chunk['source']}`")
                    st.caption(chunk['content'][:200] + "...")
                    st.divider()
            
            # Cache the response
            cache.set(prompt, response)
            
            # Add performance note
            st.caption(f"⚡ Generated in real-time • Session: {st.session_state.session_id}")
    
    # Add assistant message to history
    st.session_state.messages.append({"role": "assistant", "content": response})
    
    # Auto-scroll to bottom
    st.markdown("""
        <script>
            const streamlitDoc = window.parent.document;
            const main = streamlitDoc.querySelector('section.main');
            if (main) {
                main.scrollTo({ top: main.scrollHeight, behavior: 'smooth' });
            }
        </script>
    """, unsafe_allow_html=True)

# -----------------------------------
# FOOTER
# -----------------------------------
st.markdown("""
<div class="footer">
    <strong>Uganda Legal AI</strong> • Grounded Legal Intelligence • 
    <a href="#" style="color: #FFCD00;">About</a> • 
    <a href="#" style="color: #FFCD00;">Disclaimer</a> • 
    <a href="#" style="color: #FFCD00;">Contact</a>
    <br>
    <small>This AI provides legal information, not legal advice. Always consult a qualified lawyer.</small>
</div>
""", unsafe_allow_html=True)

# Clear cache button in sidebar
with st.sidebar:
    st.divider()
    if st.button("🗑️ Clear Session Cache", use_container_width=True):
        cache.clear_session()
        st.session_state.messages = []
        st.rerun()