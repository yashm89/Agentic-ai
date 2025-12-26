"""
Tavily Search Chatbot - Level 4 (LangGraph Agent)
"""

import streamlit as st

# Choose agent level
AGENT_LEVEL = st.sidebar.selectbox(
    "🤖 Agent Level",
    ["Level 3: LangChain Agent", "Level 4: LangGraph Agent"],
    index=1  # Default to Level 4
)

if AGENT_LEVEL == "Level 4: LangGraph Agent":
    from graph_agent import get_answer, clear_memory
    st.sidebar.success("✅ Using LangGraph (Advanced)")
else:
    from search_service import get_answer, clear_memory
    st.sidebar.info("ℹ️ Using LangChain Agent (Simple)")

# Page Config
st.set_page_config(
    page_title="Search Assistant",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');
    
    .stApp {
        background: #1a1a2e !important;
    }
    
    .header {
        text-align: center;
        padding: 1.5rem 0;
        margin-bottom: 1rem;
    }
    
    .header h1 {
        color: #fff !important;
        font-family: 'Inter', sans-serif;
        font-size: 1.8rem;
        font-weight: 600;
        margin: 0;
    }
    
    .header p {
        color: #888 !important;
        font-size: 0.9rem;
        margin: 0.3rem 0 0 0;
    }
    
    .user-bubble {
        background: #3a3a5c;
        color: #fff !important;
        padding: 0.9rem 1.1rem;
        border-radius: 18px 18px 4px 18px;
        margin: 0.8rem 0;
        margin-left: 25%;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        line-height: 1.5;
    }
    
    .bot-bubble {
        background: #2d2d4a;
        color: #e0e0e0 !important;
        padding: 1rem 1.2rem;
        border-radius: 18px 18px 18px 4px;
        margin: 0.8rem 0;
        margin-right: 15%;
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        line-height: 1.7;
        border-left: 3px solid #6c63ff;
    }
    
    .sources {
        margin-top: 0.8rem;
        padding-top: 0.6rem;
        border-top: 1px solid #4a4a6a;
        font-size: 0.8rem;
    }
    
    .sources a {
        color: #6c63ff !important;
        text-decoration: none;
        margin-right: 0.8rem;
    }
    
    .sources a:hover {
        text-decoration: underline;
    }
    
    .stTextInput > div > div > input {
        background: #2d2d4a !important;
        border: 1px solid #4a4a6a !important;
        border-radius: 20px !important;
        color: #fff !important;
        padding: 0.8rem 1.2rem !important;
        font-size: 0.95rem;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #6c63ff !important;
    }
    
    .stTextInput > div > div > input::placeholder {
        color: #888 !important;
    }
    
    .stForm [data-testid="stFormSubmitButton"] > button {
        background: #6c63ff !important;
        color: #fff !important;
        border: none !important;
        border-radius: 20px !important;
        padding: 0.6rem 1.5rem !important;
        font-weight: 500;
    }
    
    .stForm [data-testid="stFormSubmitButton"] > button:hover {
        background: #5a52e0 !important;
    }
    
    div[data-testid="stStatusWidget"] {
        background: #2d2d4a !important;
        border: 1px solid #4a4a6a !important;
        border-radius: 12px !important;
    }
    
    #MainMenu, footer, header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# Session State
if 'messages' not in st.session_state:
    st.session_state.messages = []

# Header
st.markdown("""
<div class="header">
    <h1>🤖 Search Assistant</h1>
    <p>Ask anything • Press Enter to send • Level 4: LangGraph</p>
</div>
""", unsafe_allow_html=True)

# Display Chat Messages
for msg in st.session_state.messages:
    if msg['type'] == 'user':
        st.markdown(f'<div class="user-bubble">{msg["text"]}</div>', unsafe_allow_html=True)
    else:
        sources_html = ""
        if msg.get('sources'):
            links = " ".join([f'<a href="{s["url"]}" target="_blank">🔗 {s["domain"]}</a>' for s in msg['sources'][:2]])
            sources_html = f'<div class="sources">{links}</div>'
        st.markdown(f'<div class="bot-bubble">{msg["text"]}{sources_html}</div>', unsafe_allow_html=True)

# Input Form
with st.form(key="chat_form", clear_on_submit=True):
    col1, col2 = st.columns([5, 1])
    with col1:
        query = st.text_input("", placeholder="Type your question and press Enter...", label_visibility="collapsed")
    with col2:
        submit = st.form_submit_button("Send")

# Handle Input
if submit and query:
    # Add user message
    st.session_state.messages.append({'type': 'user', 'text': query})
    
    # Get answer with loading animation
    with st.status("🔍 Searching...", expanded=True) as status:
        st.write("📡 Searching the web...")
        result = get_answer(query)
        st.write("✨ Generating response...")
        status.update(label="✅ Done!", state="complete", expanded=False)
    
    # Add bot response
    st.session_state.messages.append({
        'type': 'bot',
        'text': result['answer'],
        'sources': result['sources']
    })
    
    st.rerun()

# Clear Chat Button
st.markdown("---")
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        clear_memory()
        st.rerun()
