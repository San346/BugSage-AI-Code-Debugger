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
    fixed = fixed.replace("def ", "def ").replace("):\n", "):