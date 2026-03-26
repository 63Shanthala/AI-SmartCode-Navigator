# app.py

import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv

# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------
load_dotenv(dotenv_path=".env", override=True)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    st.error("❌ GEMINI_API_KEY not found. Please add it to your .env file.")
    st.stop()

genai.configure(api_key=API_KEY)

DEFAULT_GEMINI_MODEL = "models/gemini-2.5-flash"

# --------------------------------------------------
# Import Project Modules
# --------------------------------------------------
from code_summarizer.summarizer import summarize_large_code
from code_summarizer.search import semantic_code_search
from code_summarizer.graph_generator import build_dependency_graph_from_code
from code_summarizer.completer import complete_code_ai
from code_summarizer.ast_navigator import (
    extract_functions_and_calls,
    build_call_graph,
    graph_to_dot
)

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------
st.set_page_config(
    page_title="AI-Powered Smart Code Base Navigation",
    page_icon="🌸",
    layout="wide"
)

# --------------------------------------------------
# Cherry Blossom Premium UI with Amazing Hover Effects
# --------------------------------------------------
st.markdown("""
<style>
/* Import Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700;800&display=swap');

/* Global Styles */
* {
    font-family: 'Poppins', sans-serif;
}

/* Animated Background - Deep Navy with subtle animation */
.stApp {
    background: linear-gradient(-45deg, #1a1a2e, #16213e, #0f3460, #1a1a2e);
    background-size: 400% 400%;
    animation: gradientShift 20s ease infinite;
}

@keyframes gradientShift {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Main Header - Beautiful Cherry Blossom Gradient */
.main-header {
    background: linear-gradient(135deg, #ec4899 0%, #f472b6 25%, #fb7185 50%, #f43f5e 75%, #ec4899 100%);
    background-size: 200% 200%;
    animation: gradientMove 8s ease infinite;
    padding: 55px;
    border-radius: 35px;
    text-align: center;
    box-shadow: 0 25px 70px rgba(236, 72, 153, 0.6);
    margin-bottom: 45px;
    position: relative;
    overflow: hidden;
    border: 2px solid rgba(255, 255, 255, 0.2);
}

@keyframes gradientMove {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}

/* Floating particles effect */
.main-header::before {
    content: '';
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: linear-gradient(45deg, transparent, rgba(255, 255, 255, 0.15), transparent);
    animation: shine 5s infinite;
    pointer-events: none;
}

@keyframes shine {
    0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
    100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
}

.main-header h1 {
    font-size: 4em;
    color: white;
    margin-bottom: 15px;
    font-weight: 800;
    text-shadow: 0 5px 25px rgba(0, 0, 0, 0.4);
    position: relative;
    z-index: 1;
    letter-spacing: -1px;
}

.main-header p {
    font-size: 1.5em;
    color: rgba(255, 255, 255, 0.95);
    font-weight: 300;
    text-shadow: 0 3px 15px rgba(0, 0, 0, 0.3);
    position: relative;
    z-index: 1;
}

/* Section Headers - Pink Gradient Cards */
.section-header {
    background: linear-gradient(135deg, #fda4af 0%, #fb7185 50%, #ec4899 100%);
    padding: 25px 42px;
    border-radius: 25px;
    font-size: 2em;
    font-weight: 700;
    color: white;
    box-shadow: 0 10px 35px rgba(236, 72, 153, 0.5);
    margin: 40px 0 30px;
    position: relative;
    overflow: hidden;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    border: 2px solid rgba(255, 255, 255, 0.3);
}

.section-header:hover {
    transform: translateX(15px) scale(1.02);
    box-shadow: 0 15px 50px rgba(244, 63, 94, 0.7);
}

.section-header::after {
    content: '';
    position: absolute;
    right: -40px;
    top: -40px;
    width: 120px;
    height: 120px;
    background: rgba(255, 255, 255, 0.15);
    border-radius: 50%;
    transition: all 0.4s ease;
}

.section-header:hover::after {
    transform: scale(1.5);
    opacity: 0;
}

/* Input Fields - Enhanced styling */
.stTextArea textarea,
.stTextInput input {
    background: rgba(255, 255, 255, 0.97) !important;
    color: #1a1a2e !important;
    border-radius: 22px !important;
    font-family: 'JetBrains Mono', 'Courier New', monospace !important;
    font-size: 1.05em !important;
    box-shadow: inset 0 4px 15px rgba(236, 72, 153, 0.12), 0 4px 15px rgba(0, 0, 0, 0.1) !important;
    border: 2px solid rgba(236, 72, 153, 0.25) !important;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    padding: 15px !important;
}

.stTextArea textarea:focus,
.stTextInput input:focus {
    border: 2px solid #ec4899 !important;
    box-shadow: 0 0 0 5px rgba(236, 72, 153, 0.25), inset 0 4px 15px rgba(236, 72, 153, 0.15) !important;
    transform: translateY(-3px);
    background: white !important;
}

.stTextArea textarea::placeholder,
.stTextInput input::placeholder {
    color: #9ca3af !important;
    opacity: 1 !important;
}

/* Labels */
.stTextArea label,
.stTextInput label {
    color: #fda4af !important;
    font-weight: 700 !important;
    font-size: 1.15em !important;
    margin-bottom: 10px !important;
    text-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}
            
.stTextArea textarea,
.stTextInput input {
    caret-color: #000 !important;  /* Makes cursor black */
}

/* AMAZING BUTTON HOVER EFFECTS */
.stButton button {
    background: linear-gradient(135deg, #ec4899, #f472b6, #fb7185) !important;
    color: white !important;
    font-size: 1.15em !important;
    font-weight: 700 !important;
    border-radius: 22px !important;
    padding: 20px 30px !important;
    border: 2px solid rgba(255, 255, 255, 0.3) !important;
    box-shadow: 0 10px 30px rgba(236, 72, 153, 0.5) !important;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
    position: relative !important;
    overflow: hidden !important;
    cursor: pointer !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}

/* Ripple effect on buttons */
.stButton button::before {
    content: '' !important;
    position: absolute !important;
    top: 50% !important;
    left: 50% !important;
    width: 0 !important;
    height: 0 !important;
    border-radius: 50% !important;
    background: rgba(255, 255, 255, 0.4) !important;
    transform: translate(-50%, -50%) !important;
    transition: width 0.8s ease, height 0.8s ease !important;
}

.stButton button:hover::before {
    width: 400px !important;
    height: 400px !important;
}

/* Main hover effect */
.stButton button:hover {
    background: linear-gradient(135deg, #f43f5e, #ec4899, #f472b6) !important;
    transform: translateY(-8px) scale(1.08) !important;
    box-shadow: 0 20px 50px rgba(244, 63, 94, 0.8), 0 0 30px rgba(236, 72, 153, 0.5) !important;
    border-color: rgba(255, 255, 255, 0.5) !important;
}

/* Active/Click effect */
.stButton button:active {
    transform: translateY(-3px) scale(1.03) !important;
    box-shadow: 0 10px 30px rgba(236, 72, 153, 0.6) !important;
}

/* Glow pulse animation for buttons */
@keyframes buttonGlow {
    0%, 100% {
        box-shadow: 0 10px 30px rgba(236, 72, 153, 0.5);
    }
    50% {
        box-shadow: 0 10px 40px rgba(244, 63, 94, 0.7), 0 0 25px rgba(236, 72, 153, 0.4);
    }
}

.stButton button {
    animation: buttonGlow 3s ease-in-out infinite !important;
}

/* Result Box - Enhanced */
.result-box {
    background: rgba(255, 255, 255, 0.98);
    color: #1a1a2e;
    padding: 40px;
    border-radius: 28px;
    box-shadow: 0 20px 60px rgba(236, 72, 153, 0.35);
    border: 2px solid rgba(236, 72, 153, 0.25);
    margin-top: 25px;
    animation: fadeInUp 0.7s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    position: relative;
    overflow: hidden;
}

.result-box::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(236, 72, 153, 0.1), transparent);
    transition: left 0.8s ease;
}

.result-box:hover::before {
    left: 100%;
}

@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(40px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.result-box h3 {
    color: #ec4899;
    font-weight: 800;
    margin-bottom: 25px;
    font-size: 1.8em;
    text-shadow: 0 2px 10px rgba(236, 72, 153, 0.2);
}

/* Spinner */
.stSpinner > div {
    border-top-color: #ec4899 !important;
    border-right-color: #f472b6 !important;
}

/* Download Button Special Styling */
.stDownloadButton button {
    background: linear-gradient(135deg, #fb7185, #ec4899, #f43f5e) !important;
    transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
}

.stDownloadButton button:hover {
    background: linear-gradient(135deg, #f43f5e, #ec4899, #fb7185) !important;
    transform: translateY(-6px) scale(1.05) !important;
    box-shadow: 0 15px 45px rgba(236, 72, 153, 0.6) !important;
}

/* Expander Styling */
.streamlit-expanderHeader {
    background: linear-gradient(135deg, #fda4af, #fb7185) !important;
    border-radius: 15px !important;
    color: white !important;
    font-weight: 700 !important;
    transition: all 0.3s ease !important;
    padding: 15px !important;
}

.streamlit-expanderHeader:hover {
    background: linear-gradient(135deg, #fb7185, #ec4899) !important;
    transform: translateX(10px);
    box-shadow: 0 5px 20px rgba(236, 72, 153, 0.4);
}

/* Code Blocks */
.stCodeBlock {
    border-radius: 18px !important;
    box-shadow: 0 10px 30px rgba(0, 0, 0, 0.25) !important;
    border: 2px solid rgba(236, 72, 153, 0.2) !important;
}

/* Footer */
.footer {
    text-align: center;
    margin-top: 60px;
    padding: 30px;
    color: #fda4af;
    font-size: 1.1em;
    background: rgba(255, 255, 255, 0.05);
    border-radius: 25px;
    backdrop-filter: blur(15px);
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.footer strong {
    color: #fb7185;
    font-weight: 700;
}

/* Custom Scrollbar - Cherry Blossom Theme */
::-webkit-scrollbar {
    width: 14px;
}

::-webkit-scrollbar-track {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 10px;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #ec4899, #fb7185);
    border-radius: 10px;
    border: 2px solid rgba(26, 26, 46, 0.5);
}

::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(135deg, #f43f5e, #ec4899);
}

/* Success/Error messages */
.stSuccess {
    background-color: rgba(134, 239, 172, 0.2) !important;
    border-left: 4px solid #86efac !important;
}

.stError {
    background-color: rgba(252, 165, 165, 0.2) !important;
    border-left: 4px solid #fca5a5 !important;
}

/* Info messages */
.stInfo {
    background-color: rgba(147, 197, 253, 0.2) !important;
    border-left: 4px solid #93c5fd !important;
}

/* Add this inside your <style> tag, after the textarea/input styling */
/* 🔥 TEXT CONTRAST FIX */

/* Global text visibility */
body, p, span, div {
    color: #f9fafb !important;
}

/* Headings */
h1, h2, h3, h4, h5, h6 {
    color: #ffffff !important;
}

/* Markdown (LLM output issue fix) */
.stMarkdown {
    color: #f9fafb !important;
}

/* Result box text (keep dark on white) */
.result-box {
    color: #111827 !important;
}

/* Fix random faded Streamlit classes */
.css-1d391kg, .css-ffhzg2 {
    color: #f9fafb !important;
}
</style>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Header
# --------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>🌸 AI-Powered Smart Python Code Base Navigator</h1>
    <p style="font-family: 'Trebuchet MS', sans-serif;">
        Understand • Explore • Navigate Large Codebases with AI
    </p>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------
# Input Section
# --------------------------------------------------
st.markdown('<div class="section-header">📄 Code Input</div>', unsafe_allow_html=True)

code_input = st.text_area(
    "Paste your Python code here:",
    height=350,
    placeholder="""# Paste your Python code here...
# Example:
def greet(name):
    return f"Hello, {name}!"
    
print(greet("World"))
"""
)

search_query = st.text_input(
    "🔎 Semantic Search Query",
    placeholder="Example: What does the greet function do?"
)

# --------------------------------------------------
# Operation Buttons with Amazing Hover Effects
# --------------------------------------------------
st.markdown('<div class="section-header">✨ Choose Operation</div>', unsafe_allow_html=True)

cols = st.columns(5)
operations = [
    ("📝 Summary", "summary"),
    ("🔍 Search", "search"),
    ("📈 Graph", "graph"),
    ("✍ Complete", "complete"),
    ("🧭 Navigate", "navigate")
]

if "operation" not in st.session_state:
    st.session_state.operation = None

for col, (label, op) in zip(cols, operations):
    with col:
        if st.button(label, use_container_width=True):
            st.session_state.operation = op

# --------------------------------------------------
# Operations Logic
# --------------------------------------------------
if st.session_state.operation == "summary" and code_input:
    with st.spinner("✨ Generating summary..."):
        result = summarize_large_code(code_input, DEFAULT_GEMINI_MODEL)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown("### ✨ Code Summary")
        st.markdown(result)
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.operation == "search" and code_input and search_query:
    with st.spinner("🔍 Searching code..."):
        result = semantic_code_search(code_input, search_query, DEFAULT_GEMINI_MODEL)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.markdown("### 💡 Search Result")
        st.markdown(result)
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.operation == "graph" and code_input:
    with st.spinner("📈 Building dependency graph..."):
        fig = build_dependency_graph_from_code(code_input)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.pyplot(fig)
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.operation == "complete" and code_input:
    with st.spinner("✍ Completing code..."):
        completed_code = complete_code_ai(code_input, DEFAULT_GEMINI_MODEL)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.code(completed_code, language="python")
        st.download_button("⬇ Download Code", completed_code, "completed_code.py")
        st.markdown('</div>', unsafe_allow_html=True)

elif st.session_state.operation == "navigate" and code_input:
    with st.spinner("🧭 Analyzing code structure..."):
        functions, calls = extract_functions_and_calls(code_input)
        st.markdown('<div class="result-box">', unsafe_allow_html=True)

        st.markdown("### 📌 Functions Detected")
        for func in functions:
            with st.expander(f"🔸 {func['name']} (Lines {func['lineno']}–{func['end_lineno']})"):
                st.code(func['code'], language="python")

        st.markdown("### 🕸️ Call Graph")
        graph = build_call_graph(calls)
        st.graphviz_chart(graph_to_dot(graph))

        st.markdown('</div>', unsafe_allow_html=True)

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("""
<div class="footer">
    🌸 <strong>Built to inspire, explore, and grow and with ❤️</strong> 
</div>
""", unsafe_allow_html=True)