# error_detector.py
# Detects syntax errors (via compile) and optionally runtime errors by executing in a subprocess.

import subprocess
import tempfile
import sys
import os

def detect_syntax(code: str) -> dict:
    """Return {'ok': True} or {'ok': False, 'error': '...'}"""
    try:
        compile(code, "<string>", "exec")
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def detect_runtime(code: str, timeout: int = 3) -> dict:
    """Run the code in a subprocess and capture runtime errors/timeouts"""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as tf:
        tf.write(code)
        tf.flush()
        path = tf.name
    try:
        res = subprocess.run([sys.executable, path], capture_output=True, text=True, timeout=timeout)
        if res.returncode != 0:
            return {"ok": False, "stderr": res.stderr, "stdout": res.stdout}
        return {"ok": True, "stdout": res.stdout}
    except subprocess.TimeoutExpired:
        return {"ok": False, "stderr": "TimeoutExpired"}
    except Exception as e:
        return {"ok": False, "stderr": str(e)}
    finally:
        try:
            os.remove(path)
        except Exception:
            pass
