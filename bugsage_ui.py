import streamlit as st
from difflib import HtmlDiff
import openai

st.set_page_config(page_title="BugSage - AI Bug Fix Generator", layout="wide")

# --- Sidebar ---
st.sidebar.title("⚙️ BugSage Settings")
model_choice = st.sidebar.radio("Choose Model:", ["OpenAI", "Local Hugging Face"])
auto_highlight = st.sidebar.checkbox("Enable Auto Syntax Highlight", True)

st.markdown(
    "<h1 style='text-align:center; color:#6A5ACD;'>🐍 BugSage - AI Bug Fix Generator</h1>",
    unsafe_allow_html=True
)
st.markdown(
    "<p style='text-align:center; color:#555;'>Automatically detect, highlight, and fix Python bugs using LLMs 🚀</p>",
    unsafe_allow_html=True
)

# --- Input Section ---
buggy_code = st.text_area("🧩 Paste your buggy Python code here:", height=250)

if st.button("🔍 Analyze & Fix"):
    if buggy_code.strip() == "":
        st.warning("Please paste some code first!")
    else:
        # Fake AI analysis (replace with real API logic)
        st.subheader("🧠 Bug Analysis")
        st.markdown(
            "<div style='background-color:#ffe6e6; padding:10px; border-radius:10px;'>"
            "SyntaxError: Missing colon in function definition (line 2)<br>"
            "IndentationError: Unexpected indent (line 5)"
            "</div>", unsafe_allow_html=True
        )

        fixed_code = buggy_code.replace("def", "def:").replace("print", "print()")  # dummy fix

        # --- Code Comparison ---
        st.subheader("🔄 Comparison View: Buggy vs Fixed Code")
        diff = HtmlDiff().make_table(
            buggy_code.splitlines(),
            fixed_code.splitlines(),
            fromdesc="Buggy Code",
            todesc="Fixed Code",
            context=True
        )
        st.markdown(f"<div style='background-color:#f4f4f4;'>{diff}</div>", unsafe_allow_html=True)

        # --- Download Option ---
        st.download_button("⬇️ Download Fixed Code", fixed_code, "fixed_code.py")

# --- Footer ---
st.markdown(
    "<hr><p style='text-align:center; color:gray;'>💡 Powered by OpenAI & Hugging Face | BugSage 2025</p>",
    unsafe_allow_html=True
)
