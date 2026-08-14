import os
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch

# 🚀 Load the model
print("🔧 Loading Salesforce CodeGen model...")
tokenizer = AutoTokenizer.from_pretrained("Salesforce/codegen-350M-mono")
model = AutoModelForCausalLM.from_pretrained("Salesforce/codegen-350M-mono", torch_dtype=torch.float32)
model.eval()

# 📁 Folder containing .py files
INPUT_DIR = "./"   # or specify a path like "C:/Users/sanrenran/OneDrive/llm-bugfix/test_files"

# 🗂️ Make output folder
OUTPUT_DIR = os.path.join(INPUT_DIR, "fixed_files")
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fix_code(code_snippet):
    """Send buggy code to the LLM and get corrected version."""
    prompt = f"""
### Task: Fix the bugs in the following Python code.

Input:
{code_snippet}

### Fixed:
"""
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=150)
    fixed = tokenizer.decode(outputs[0], skip_special_tokens=True)
    
    # Extract only the fixed part
    if "### Fixed:" in fixed:
        fixed = fixed.split("### Fixed:")[1].strip()
    return fixed

# 🔍 Scan folder for .py files
for filename in os.listdir(INPUT_DIR):
    if filename.endswith(".py") and filename != "auto_fixer.py":
        file_path = os.path.join(INPUT_DIR, filename)
        print(f"🧩 Fixing: {filename}")
        with open(file_path, "r", encoding="utf-8") as f:
            buggy_code = f.read()

        fixed_code = fix_code(buggy_code)

        # Save the fixed version
        output_path = os.path.join(OUTPUT_DIR, filename.replace(".py", "_fixed.py"))
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(fixed_code)
        print(f"✅ Saved fixed file to: {output_path}\n")

print("🎉 All files processed! Check the 'fixed_files' folder.")
