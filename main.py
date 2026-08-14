import ast
import subprocess
import tempfile
from rich.console import Console
from rich.syntax import Syntax

console = Console()

# 🔍 Step 1: Check for syntax errors using built-in AST
def check_syntax(code: str):
    try:
        ast.parse(code)
        return True, "✅ No syntax errors detected."
    except SyntaxError as e:
        return False, f"❌ Syntax error: {e}"

# 🧩 Step 2: Simple AI-free auto-fix for common issues
def auto_fix_code(code: str):
    fixed = code

    # Add missing colon after function or if/for/while definitions
    fixed = fixed.replace("def ", "def ").replace("):\n", "):\n")
    if "(" in fixed and "):" not in fixed:
        fixed = fixed.replace(")\n", "):\n")

    # Fix indentation (basic)
    lines = fixed.splitlines()
    for i, line in enumerate(lines):
        if line.strip().startswith("return") and not line.startswith("    "):
            lines[i] = "    " + line.strip()
    fixed = "\n".join(lines)

    return fixed

# ⚙️ Step 3: Run static analysis with flake8
def run_static_analysis(code: str):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w") as temp:
        temp.write(code)
        temp.flush()
        result = subprocess.run(["flake8", temp.name], capture_output=True, text=True)
    return result.stdout.strip()

# 🧠 Step 4: Test if the fixed code actually runs
def test_run(code: str):
    try:
        exec(code, {})
        return True, "✅ Code runs successfully!"
    except Exception as e:
        return False, f"❌ Runtime error: {e}"

# 🚀 Step 5: Main process
if __name__ == "__main__":
    console.print("🔍 Running static analysis...", style="bold yellow")

    buggy_code = """\ndef add_numbers(a, b)\nreturn a + b\n"""  # sample buggy code

    ok, msg = check_syntax(buggy_code)
    console.print(msg, style="bold red" if not ok else "bold green")

    # Run static analysis
    result = run_static_analysis(buggy_code)
    if result:
        console.print(result, style="red")

    console.print("\n🤖 Auto-fixing code...", style="bold cyan")
    fixed_code = auto_fix_code(buggy_code)

    console.print("\n--- Original Code ---", style="bold magenta")
    console.print(Syntax(buggy_code, "python", theme="monokai", line_numbers=True))

    console.print("\n--- Fixed Code ---", style="bold green")
    console.print(Syntax(fixed_code, "python", theme="monokai", line_numbers=True))

    ok, msg = test_run(fixed_code)
    console.print("\n" + msg, style="bold blue")
