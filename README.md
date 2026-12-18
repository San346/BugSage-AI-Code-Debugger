# BugSage — AI-Assisted Python Code Debugging

BugSage is a Python code-debugging project that brings together lightweight error checks, code-fix strategies, code comparison, and test execution utilities. It includes a Streamlit interface and supporting modules for experimenting with LLM-assisted and rule-based Python fixes.

> **Project status:** The repository contains both reusable fixing/testing modules and Streamlit UI prototypes. The current `app.py` and `bugsage_ui.py` interfaces still contain simulated/demo fix behaviour; they do not yet wire the complete `llm_fixer.py` workflow into the UI.

## Features and components

- **LLM-assisted fixing:** `llm_fixer.py` provides a common `fix_code()` entry point with OpenAI, local Hugging Face, and deterministic fallback paths.
- **Rule-based fallback:** Applies a small set of conservative text-based corrections for common typos and selected syntax/indentation patterns. It is not a general-purpose Python repair engine.
- **Syntax and runtime checks:** `error_detector.py` checks whether code compiles and can run submitted code in a subprocess with a timeout.
- **Automated file testing:** `auto_test_runner.py` scans a target directory for Python files, checks syntax, runs each file, and writes a CSV results summary. It can also invoke pytest when a suitable `tests/` directory is present.
- **Code comparison:** `diff_viewer.py` creates unified diffs and basic line-change statistics.
- **Streamlit prototypes:** `app.py` and `bugsage_ui.py` provide UI experiments for uploading or entering Python code and viewing output.

## Repository modules

| File | Purpose |
|---|---|
| `app.py` | Streamlit file-upload UI prototype |
| `bugsage_ui.py` | Streamlit code-input and comparison UI prototype |
| `llm_fixer.py` | OpenAI/local Hugging Face/deterministic fixing strategies |
| `error_detector.py` | Syntax and optional runtime checks |
| `diff_viewer.py` | Unified diff and change statistics |
| `auto_test_runner.py` | Batch syntax/runtime checks and CSV reporting |
| `auto_fixer.py` | Additional auto-fixing implementation |
| `fix_with_validation.py` | Additional fixing/validation workflow |

The exact set of files may vary by repository revision.

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/San346/BugSage-AI-Code-Debugger.git
cd BugSage-AI-Code-Debugger
```

### 2. Create and activate a virtual environment

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Launch the Streamlit prototype

```bash
streamlit run app.py
```

Open the local URL printed by Streamlit in your browser.

> The current Streamlit interface uses placeholder/simulated correction logic. The reusable LLM and fallback functions are in `llm_fixer.py`; integrating those functions into the UI is a follow-up development task.

## Using the fixing module

The `fix_code()` function in `llm_fixer.py` accepts source code and a preferred strategy:

```python
from llm_fixer import fix_code

source = """
def greet(name)
    pritn("Hello", name)
"""

result = fix_code(source, prefer="deterministic")

print("Method:", result["method"])
print(result["fixed"])
```

Available preferences:

- `"deterministic"` — use the built-in rule-based fallback.
- `"local"` — attempt to load the configured Hugging Face model, then fall back if unavailable.
- `"openai"` — attempt the OpenAI path when a key is supplied, then try the local model and deterministic fallback.

The local model configured in the current source is `Salesforce/codegen-350M-mono`. The first local-model use may need to download model files and can require substantial memory.

### OpenAI integration note

The current `llm_fixer.py` uses the legacy OpenAI Python SDK interface (`openai.ChatCompletion.create`). For compatibility with that implementation, `requirements.txt` constrains the OpenAI package to versions below 1.0. If you upgrade to the modern OpenAI SDK, update the API calls in `llm_fixer.py` as well.

Never commit API keys. Pass secrets at runtime through a secure configuration mechanism when you integrate the OpenAI path into an application.

## Running the test utility

Place Python files to inspect in a directory such as `test_files/`, then run:

```bash
python auto_test_runner.py --target test_files --timeout 5
```

The script writes a CSV report (default: `results.csv`) containing syntax status, runtime status, execution time, and captured output/error snippets.

**Safety warning:** `auto_test_runner.py` and `error_detector.py` execute Python code in subprocesses. A subprocess timeout is not a security sandbox. Only run code you trust, and do not use these utilities to execute untrusted submissions on a machine containing sensitive files or credentials.

## Limitations and planned improvements

- Connect the Streamlit interface to the shared `llm_fixer.fix_code()` workflow.
- Replace legacy OpenAI SDK calls with the current SDK interface.
- Strengthen syntax-aware repairs and validate proposed changes before presenting them as fixes.
- Add isolated execution for untrusted code.
- Add automated unit tests for each fixing strategy and error-detection path.
- Add screenshots and a recorded demo after the interface workflow is integrated.

## Technology stack

Python · Streamlit · OpenAI API (legacy SDK interface in current implementation) · Hugging Face Transformers · PyTorch · Python standard library (`subprocess`, `difflib`, `re`, `compile`)

## Disclaimer

BugSage is an experimental developer-assistance project. Automatically generated changes may be incorrect or incomplete. Review fixes and run appropriate tests before using modified code in a real project.
