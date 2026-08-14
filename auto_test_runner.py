"""
auto_test_runner.py

Purpose:
 - For each Python file in `target_dir` (default: ./test_files), run:
    1) Syntax check (compile)
    2) Runtime execution in a subprocess with timeout (captures stdout/stderr)
 - If a tests/ folder exists, run `pytest` and include results.
 - Output a CSV summary: results.csv with columns:
    filename, syntax_ok, runtime_ok, runtime_sec, stdout_snippet, stderr_snippet, notes

Usage:
    python auto_test_runner.py --target test_files --timeout 5
"""

import os
import sys
import argparse
import time
import subprocess
import csv
import tempfile

def syntax_check(code: str):
    try:
        compile(code, "<string>", "exec")
        return True, ""
    except Exception as e:
        return False, str(e)

def runtime_run(code_path: str, timeout: int = 5):
    try:
        t0 = time.time()
        proc = subprocess.run([sys.executable, code_path], capture_output=True, text=True, timeout=timeout)
        t1 = time.time()
        sec = t1 - t0
        ok = (proc.returncode == 0)
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        return ok, sec, stdout[:1000], stderr[:1000]
    except subprocess.TimeoutExpired:
        return False, timeout, "", "TimeoutExpired"
    except Exception as e:
        return False, 0.0, "", str(e)

def find_py_files(target_dir: str):
    paths = []
    for root, _, files in os.walk(target_dir):
        for fname in files:
            if fname.endswith(".py"):
                paths.append(os.path.join(root, fname))
    return paths

def run_pytest_if_any():
    if os.path.exists("tests") and any(f.endswith(".py") for f in os.listdir("tests")):
        print("Running pytest ...")
        try:
            proc = subprocess.run([sys.executable, "-m", "pytest", "-q"], capture_output=True, text=True, timeout=300)
            return True, proc.stdout + "\n" + proc.stderr
        except Exception as e:
            return False, str(e)
    return None, "No tests found."

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=str, default="test_files", help="Target folder with .py files")
    parser.add_argument("--timeout", type=int, default=5, help="Timeout per script (seconds)")
    parser.add_argument("--out", type=str, default="results.csv", help="Output CSV file")
    args = parser.parse_args()

    if not os.path.exists(args.target):
        print(f"Target folder '{args.target}' not found.")
        sys.exit(1)

    pyfiles = find_py_files(args.target)
    if not pyfiles:
        print("No Python files found in target folder.")
        sys.exit(0)

    rows = []
    for p in pyfiles:
        name = os.path.relpath(p, args.target)
        print(f"Processing: {name}")
        with open(p, "r", encoding="utf-8") as f:
            code = f.read()
        syn_ok, syn_err = syntax_check(code)
        if not syn_ok:
            rows.append([name, "FALSE", "FALSE", 0.0, "", syn_err, "syntax_error"])
            print(f"  Syntax error: {syn_err}")
            continue
        # write code to temp file to run
        ok, sec, stdout, stderr = runtime_run(p, timeout=args.timeout)
        note = ""
        if not ok and stderr:
            note = "runtime_error"
        elif not ok:
            note = "unknown_error"
        rows.append([name, "TRUE" if syn_ok else "FALSE", "TRUE" if ok else "FALSE", round(sec, 3), stdout.replace("\n","\\n"), stderr.replace("\n","\\n"), note])
        print(f"  Runtime ok: {ok}, time: {sec:.2f}s")

    # Save CSV
    with open(args.out, "w", newline="", encoding="utf-8") as csvf:
        writer = csv.writer(csvf)
        writer.writerow(["filename", "syntax_ok", "runtime_ok", "runtime_sec", "stdout_snippet", "stderr_snippet", "notes"])
        writer.writerows(rows)
    print(f"Results written to {args.out}")

    # Try pytest if tests/ present
    pytest_result, pytest_info = run_pytest_if_any()
    if pytest_result is not None:
        print("Pytest output:")
        print(pytest_info)

if __name__ == "__main__":
    main()
