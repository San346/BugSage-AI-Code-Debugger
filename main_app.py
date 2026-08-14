# main_app.py
import streamlit as st
import os
from llm_fixer import fix_code
from error_detector import detect_syntax, detect_runtime
from diff_viewer import unified_diff_text, simple_stats
import time
from datetime import datetime

# --- UI styling (dark, neon-ish) ---
st.set_page_config(page_title="BugSage — LLM BugFix Analyzer", layout="wide", page_icon="🤖")
st.markdown(
    """
    <style>
    .stApp { background-color: #0b0f14; color: #cbe7ff; }
    .title { color: #7df9ff; font-weight: 800; }
    .big-btn > button { background: linear-gradient(90deg,#ff7ab6,#7f5bff); color: white; }
    .stTextArea textarea { background: #071226; color: #bfefff; font-family: monospace; }
    .stCodeBlock { background: #071226; color: #bfefff; }
    </style>
    """, unsafe_allow_html=True
)

st.title("🤖 BugSage — LLM BugFix Analyzer")
st.markdown("Upload or paste buggy Python code. The system will detect errors, generate an LLM fix, show a diff and explain what changed.")

# Sidebar for options
with st.sidebar:
    st.header("⚙️ Options")
    use_openai = st.checkbox("Use OpenAI API (recommended)", value=False)
    openai_key = None
    if use_openai:
        openai_key = st.text_input("OpenAI API Key", type="password")
    use_local = st.checkbox("Use Local HF model if available", value=False)
    prefer = "openai" if use_openai else ("local" if use_local else "deterministic")
    st.markdown("---")
    st.write("Output folder:")
    out_dir = st.text_input("Output folder", value=os.path.join(os.getcwd(), "test_files", "fixed_files"))
    if not os.path.exists(out_dir):
        try:
            os.makedirs(out_dir, exist_ok=True)
        except Exception:
            pass

# Input area
st.subheader("1) Input")
uploaded = st.file_uploader("Upload a .py file (or paste code below)", type=["py"])
code_input = st.text_area("Or paste buggy code here", height=300)

if uploaded:
    code_input = uploaded.read().decode("utf-8")

if code_input and st.button("Analyze & Fix"):
    st.markdown("### 🔍 Pre-checks & Static Analysis")
    with st.spinner("Running static checks..."):
        syn = detect_syntax(code_input)
        time.sleep(0.3)
    if not syn["ok"]:
        st.error("Syntax error detected:")
        st.code(syn["error"])
    else:
        st.success("No syntax errors detected (static compile OK).")

    st.markdown("### 🧠 LLM Fixing")
    with st.spinner("Calling fixer (this may take a while for local models)..."):
        try:
            result = fix_code(code_input, prefer=prefer, openai_api_key=openai_key)
            fixed = result["fixed"]
            method = result["method"]
        except Exception as e:
            st.error(f"LLM call failed: {e}")
            fixed = ""
            method = "error"
    st.markdown(f"**Method used:** `{method}`")

    # Show before / after in two columns
    col1, col2 = st.columns([1,1])
    with col1:
        st.subheader("🐞 Original (Buggy)")
        st.code(code_input, language="python", line_numbers=True)
    with col2:
        st.subheader("✅ Fixed")
        if fixed.strip() == "":
            st.warning("No fixed code returned.")
            st.code("", language="python")
        else:
            st.code(fixed, language="python", line_numbers=True)

    # Diff
    st.subheader("🔍 Unified Diff")
    diff = unified_diff_text(code_input, fixed)
    if diff.strip() == "":
        st.info("No differences detected (LLM returned identical code).")
    else:
        st.text(diff)

    # Stats and validation
    st.subheader("🔧 Validation & Stats")
    stats = simple_stats(code_input, fixed)
    st.metric("Lines (orig → fixed)", f"{stats['orig_lines']} → {stats['fixed_lines']}")
    st.metric("Lines changed", stats["lines_changed"])

    # Validate syntax & runtime of fixed code
    syn_fix = detect_syntax(fixed)
    if syn_fix["ok"]:
        st.success("✅ Fixed code compiles (syntax OK).")
        # run it in sandbox and catch runtime errors (dangerous but helpful)
        runtime = detect_runtime(fixed)
        if runtime["ok"]:
            st.info("Runtime check: code executed without error (stdout shown).")
            if runtime.get("stdout"):
                st.code(runtime.get("stdout"))
        else:
            st.error("Runtime check failed:")
            st.code(runtime.get("stderr", "No stderr captured"))
    else:
        st.error("❌ Fixed code still has syntax errors:")
        st.code(syn_fix["error"])

    # Save fixed file
    if fixed.strip():
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_name = "fixed_output"
        out_path = os.path.join(out_dir, f"{base_name}_{timestamp}.py")
        try:
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(fixed)
            st.success(f"💾 Fixed code saved to: {out_path}")
        except Exception as e:
            st.error(f"Could not save file: {e}")

    # Optional: Ask LLM to explain changes (OpenAI required)
    if use_openai and openai_key and fixed.strip():
        if st.button("Explain the fixes (LLM)"):
            with st.spinner("Asking LLM to explain..."):
                try:
                    # call OpenAI explain via llm_fixer's OpenAI usage directly
                    import openai
                    openai.api_key = openai_key
                    explain_prompt = (
                        "You are a Python expert. The user had buggy code and this is the original:\n\n"
                        f"{code_input}\n\nThe LLM returned this fixed code:\n\n{fixed}\n\n"
                        "Explain, in bullet points, exactly what changes were made and why, focusing on syntax and logic. "
                        "Keep it short and technical."
                    )
                    resp = openai.ChatCompletion.create(
                        model="gpt-4o-mini",
                        messages=[{"role":"user","content":explain_prompt}],
                        temperature=0.0,
                        max_tokens=600
                    )
                    explanation = resp["choices"][0]["message"]["content"]
                    st.subheader("🧾 Explanation of Fixes")
                    st.markdown(explanation)
                except Exception as e:
                    st.error(f"Explain failed: {e}")

st.markdown("---")
st.caption("BugSage — LLM BugFix Analyzer · Built by you · 🔒 Local-first, optional OpenAI")
