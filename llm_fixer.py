# llm_fixer.py
# Responsible for asking an LLM to fix code.
# Supports: OpenAI API (preferred) or local HF model (if available).
# Falls back to a conservative, deterministic fixer when LLM is not available.

import os
import re

# Try to import OpenAI and transformers (both optional)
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

LOCAL_MODEL = "Salesforce/codegen-350M-mono"  # change if you have another

_local_model_loaded = False
_tokenizer = None
_model = None

def load_local_model():
    global _local_model_loaded, _tokenizer, _model
    if _local_model_loaded:
        return True
    if AutoTokenizer is None or AutoModelForCausalLM is None:
        return False
    try:
        _tokenizer = AutoTokenizer.from_pretrained(LOCAL_MODEL)
        _model = AutoModelForCausalLM.from_pretrained(LOCAL_MODEL)
        device = "cuda" if torch and torch.cuda.is_available() else "cpu"
        if torch:
            _model.to(device)
        _local_model_loaded = True
        return True
    except Exception:
        return False

# Deterministic fallback auto-fixer (conservative)
def deterministic_fix(code: str) -> str:
    fixed = code

    # common typos
    fixed = re.sub(r"\bpritn\b", "print", fixed)
    fixed = re.sub(r"\bragne\b", "range", fixed)
    fixed = re.sub(r"\bdef\s+(\w+)\s*\(([^)]*)\s+([^\)]*)\)", r"def \1(\2, \3)", fixed)

    # missing colon after def/if/for/while/else/elif/with
    fixed_lines = []
    lines = fixed.splitlines()
    for i, ln in enumerate(lines):
        s = ln.rstrip()
        if re.match(r"^\s*(def|if|for|while|elif|else|with|class)\b.*[^:]\s*$", s):
            # if probable body next line is indented -> add colon
            if i+1 < len(lines):
                ni = lines[i+1]
                if ni.strip() != "" and (len(ni) - len(ni.lstrip())) > (len(ln) - len(ln.lstrip())):
                    s = s + ":"
        fixed_lines.append(s)
    fixed = "\n".join(fixed_lines)

    # indentation for immediate 'return' lines
    fixed_lines = fixed.splitlines()
    for i, ln in enumerate(fixed_lines):
        if ln.strip().startswith("return") and not ln.startswith(" ") and i>0:
            prev = fixed_lines[i-1]
            indent = len(prev) - len(prev.lstrip())
            fixed_lines[i] = " " * (indent + 4) + ln.strip()
    fixed = "\n".join(fixed_lines)
    return fixed + ("\n" if not fixed.endswith("\n") else "")

# OpenAI-based fixer
def fix_with_openai(code: str, openai_api_key: str, model: str = "gpt-4o-mini") -> str:
    if openai is None:
        raise RuntimeError("openai package not installed.")
    openai.api_key = openai_api_key
    prompt = (
        "You are a Python expert. Fix only syntax and indentation errors in the code below.\n"
        "Return ONLY the corrected Python code and nothing else.\n\n"
        "### BUGGY CODE:\n" + code + "\n### FIXED CODE:\n"
    )
    # Use ChatCompletions if available; fallback to completions
    try:
        resp = openai.ChatCompletion.create(
            model=model,
            messages=[{"role":"user","content":prompt}],
            temperature=0.0,
            max_tokens=1500
        )
        ans = resp["choices"][0]["message"]["content"]
        # strip markdown fences if present
        ans = re.sub(r"^```(?:python)?\n", "", ans)
        ans = re.sub(r"\n```$", "", ans)
        return ans.strip() + ("\n" if not ans.endswith("\n") else "")
    except Exception as e:
        # fallback to simple completion
        resp = openai.Completion.create(engine="text-davinci-003", prompt=prompt, max_tokens=1500, temperature=0.0)
        ans = resp["choices"][0]["text"]
        ans = re.sub(r"^```(?:python)?\n", "", ans)
        ans = re.sub(r"\n```$", "", ans)
        return ans.strip() + ("\n" if not ans.endswith("\n") else "")

# Local HF-based fixer
def fix_with_local(code: str) -> str:
    ok = load_local_model()
    if not ok:
        raise RuntimeError("Local model not available.")
    prompt = "### Fix the bugs in the following Python code. Output only the corrected code.\n\n" + code + "\n\n### Fixed:\n"
    inputs = _tokenizer(prompt, return_tensors="pt").to(_model.device)
    outputs = _model.generate(**inputs, max_new_tokens=512, do_sample=False)
    text = _tokenizer.decode(outputs[0], skip_special_tokens=True)
    # extract after marker
    if "### Fixed:" in text:
        text = text.split("### Fixed:")[-1]
    # clean code fences
    text = re.sub(r"^```(?:python)?\n", "", text)
    text = re.sub(r"\n```$", "", text)
    return text.strip() + ("\n" if not text.endswith("\n") else "")

# Public API for fixer
def fix_code(code: str, prefer: str = "openai", openai_api_key: str = None) -> dict:
    """
    prefer: 'openai', 'local', or 'deterministic'
    returns dict: {'method': 'openai'|'local'|'deterministic', 'fixed': '...'}
    """
    # try OpenAI if requested and key provided
    if prefer == "openai" and openai_api_key and openai is not None:
        try:
            fixed = fix_with_openai(code, openai_api_key)
            return {"method":"openai", "fixed":fixed}
        except Exception:
            pass
    # try local model
    if prefer in ("local","openai") and AutoTokenizer is not None:
        try:
            fixed = fix_with_local(code)
            return {"method":"local", "fixed":fixed}
        except Exception:
            pass
    # fallback deterministic
    fixed = deterministic_fix(code)
    return {"method":"deterministic", "fixed":fixed}
