# main_app_bugsage.py
# BugSage — Colorful Enhanced Version (No "Phase 1" text)

import os
import re
import subprocess
import tempfile
import difflib
import json
from datetime import datetime
import streamlit as st
from streamlit_ace import st_ace

try:
    import openai
except Exception:
    openai = None

try:
    from transformers import AutoTokenizer, AutoModelForCausalLM
    import torch
except Exception:
    AutoTokenizer = None
    AutoModelForCausalLM = None
    torch = None


# ---------- Configuration ----------
LOCAL_MODEL_NAME = "Salesforce/codegen-350M-mono"
OUT_DIR_DEFAULT = os.path.join(os.getcwd(), "test_files", "fixed_files")
os.makedirs(OUT_DIR_DEFAULT, exist_ok=True)
FEEDBACK_CSV = os.path.join(os.getcwd(), "feedback.csv")
# -----------------------------------

# 🎨 Page setup and custom CSS
st.set_page_config(page_title="BugSage", layout="wide", page_icon="🪲")

st.markdown("""
    <style>
    body {
        background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
        color: #f0f0f0;
    }
    .stApp {
        background: linear-gradient(135deg, #141E30, #243B55);
    }
    h1 {
        color: #00ffff;
        text-align: center;
        font-family: 'Trebuchet MS', sans-serif;
        text-shadow: 0px 0px 10px #00ffff;
    }
    h3, h2, h4 {
        color: #a7ffeb;
    }
    .stButton>button {
        background: linear-gradient(90deg, #00c6ff, #0072ff);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.6rem 1.2rem;
        font-size: 1rem;
        transition: 0.3s;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #0072ff, #00c6ff);
        transform: scale(1.05);
    }
    .block-container {
        padding-top: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("<h1>🐞 BugSage — Smart Python Bug Fixer</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center;color:#c2f0fc;'>Auto-debug your Python code using OpenAI or Local LLMs</p>", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    use_openai = st.checkbox("Use OpenAI API", value=False)
    openai_key = ""
    if use_openai:
        openai_key = st.text_input("OpenAI API Key", type="password")
    use_local = st.checkbox("Use Local HF Model (if available)", value=False)
    if use_local and (AutoTokenizer is None or AutoModelForCausalLM is None):
        st.warning("Transformers not installed — Local HF disabled.")
        use_local = False

    out_dir = st.text_input("Output folder", value=OUT_DIR_DEFAULT)
    if not os.path.exists(out_dir):
        os.makedirs(out_dir, exist_ok=True)
        st.info(f"Created folder: {out_dir}")

# ---------- Helper Functions ----------
def deterministic_fix(code: str) -> str:
    fixed = code
    fixed = re.sub(r"\bpritn\b", "print", fixed)
    fixed = re.sub(r"\bragne\b", "range", fixed)
    lines = fixed.splitlines()
    out_lines = []
    for i, ln in enumerate(lines):
        s = ln.rstrip()
        if re.match(r"^\s*(def|if|for|while|elif|else|class)\b.*[^:]\s*$", s):
            if i + 1 < len(lines):
                ni = lines[i + 1]
                if ni.strip() != "" and (len(ni) - len(ni.lstrip())) > (len(s) - len(s.lstrip())):
                    s = s + ":"
        out_lines.append(s)
    fixed = "\n".join(out_lines)
    return fixed if fixed.endswith("\n") else fixed + "\n"

_LOCAL = {"loaded": False, "tokenizer": None, "model": None, "device": "cpu"}
def load_local_model():
    if _LOCAL["loaded"]:
        return True
    if AutoTokenizer is None:
        return False
    try:
        st.info("Loading local model...")
        _LOCAL["tokenizer"] = AutoTokenizer.from_pretrained(LOCAL_MODEL_NAME)
        _LOCAL["model"] = AutoModelForCausalLM.from_pretrained(LOCAL_MODEL_NAME)
        _LOCAL["device"] = "cuda" if torch and torch.cuda.is_available() else "cpu"
        if torch:
            _LOCAL["model"].to(_LOCAL["device"])
        _LOCAL["loaded"] = True
        st.success("✅ Local model ready!")
        return True
    except Exception as e:
        st.error(f"Load failed: {e}")
        return False

def fix_with_local(code: str) -> str:
    if not load_local_model():
        raise RuntimeError("Local model unavailable")
    tokenizer = _LOCAL["tokenizer"]
    model = _LOCAL["model"]
    prompt = f"### Fix this Python code:\n{code}\n### Fixed:\n"
    inputs = tokenizer(prompt, return_tensors="pt", truncation=True).to(_LOCAL["device"])
    outs = model.generate(**inputs, max_new_tokens=200)
    text = tokenizer.decode(outs[0], skip_special_tokens=True)
    return text.split("### Fixed:")[-1].strip()

def fix_with_openai(code: str, api_key: str, model="gpt-4o-mini"):
    openai.api_key = api_key
    prompt = f"You are a Python expert. Fix this code:\n{code}\nReturn only corrected Python code."
    resp = openai.ChatCompletion.create(model=model, messages=[{"role": "user", "content": prompt}], temperature=0)
    ans = resp["choices"][0]["message"]["content"]
    ans = re.sub(r"^```(?:python)?\n", "", ans)
    ans = re.sub(r"\n```$", "", ans)
    return ans.strip() + "\n"

def unified_diff(original: str, fixed: str) -> str:
    diff = difflib.unified_diff(
        original.splitlines(), fixed.splitlines(), fromfile="Original", tofile="Fixed", lineterm=""
    )
    return "\n".join(diff)

def syntax_check(code: str):
    try:
        compile(code, "<string>", "exec")
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def runtime_check(code: str):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as tf:
        tf.write(code)
        path = tf.name
    try:
        proc = subprocess.run([os.sys.executable, path], capture_output=True, text=True, timeout=4)
        if proc.returncode != 0:
            return {"ok": False, "stderr": proc.stderr}
        return {"ok": True, "stdout": proc.stdout}
    except Exception as e:
        return {"ok": False, "stderr": str(e)}
    finally:
        os.remove(path)

def compute_confidence(syntax_ok, runtime_ok):
    score = 50
    if syntax_ok: score += 25
    if runtime_ok: score += 25
    return score


# ---------- Streamlit UI ----------
st.markdown("### ✍️ Code Editor")
col1, col2 = st.columns(2)

with col1:
    st.markdown("**Write or Paste your Python code**")
    default_code = '''# Sample buggy code
for i in range(5)
print(i)
'''
    code_input = st_ace(value=default_code, language="python", theme="pastel_on_dark", min_lines=15)
    st.markdown("**Upload files (optional)**")
    uploaded = st.file_uploader("Upload Python files", type=["py"], accept_multiple_files=True)

with col2:
    st.markdown("**🚀 Fix Mode**")
    mode = "deterministic"
    if use_openai and openai_key:
        mode = "openai"
    elif use_local:
        mode = "local"
    st.info(f"Using mode: {mode}")

    if st.button("✨ Generate Fix"):
        with st.spinner("Fixing your code..."):
            try:
                if mode == "openai":
                    fixed = fix_with_openai(code_input, openai_key)
                elif mode == "local":
                    fixed = fix_with_local(code_input)
                else:
                    fixed = deterministic_fix(code_input)
                st.session_state["fixed"] = fixed
            except Exception as e:
                st.error(f"Error: {e}")

if "fixed" in st.session_state:
    fixed = st.session_state["fixed"]
    st.markdown("## ✅ Results")
    c1, c2 = st.columns(2)
    with c1:
        st.code(code_input, language="python")
        st.caption("Original Code")
    with c2:
        st.code(fixed, language="python")
        st.caption("Fixed Code")

    diff_text = unified_diff(code_input, fixed)
    if diff_text:
        st.markdown("### 🧩 Code Differences")
        st.text(diff_text)

    syntax_ok = syntax_check(fixed)["ok"]
    runtime_ok = runtime_check(fixed)["ok"]
    conf = compute_confidence(syntax_ok, runtime_ok)
    st.metric("Fix Confidence", f"{conf}%")

st.caption("🪲 BugSage • Smart Debugging with OpenAI or Local Models")
