from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import os
import subprocess

# ----------- Step 1: Load Model -------------
print("🔄 Loading model... please wait...")
model_name = "Salesforce/codegen-350M-mono"

tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32)

# ----------- Step 2: Define Paths -------------
input_dir = r"C:\Users\sanrenran\OneDrive\llm-bugfix\test_files"
output_dir = os.path.join(input_dir, "fixed_files")

if not os.path.exists(output_dir):
    os.makedirs(output_dir)

# ----------- Step 3: Helper Functions -------------
def fix_code_with_llm(code):
    """Use CodeGen to generate fixed version of buggy code"""
    prompt = f"### Fix the following buggy Python code:\n{code}\n### Fixed Python code:\n"
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=150, do_sample=True, temperature=0.3)
    fixed_code = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return fixed_code.split("### Fixed Python code:")[-1].strip()

def validate_python_code(code):
    """Check if code runs without syntax errors"""
    try:
        compile(code, "<string>", "exec")
        return True
    except Exception as e:
        return False

# ----------- Step 4: Process All Files -------------
print("\n🚀 Starting bug fixing process...\n")

for filename in os.listdir(input_dir):
    if filename.endswith(".py") and filename != "fix_with_validation.py":
        file_path = os.path.join(input_dir, filename)
        with open(file_path, "r") as f:
            buggy_code = f.read()

        print(f"🔍 Fixing {filename}...")

        fixed_code = fix_code_with_llm(buggy_code)

        # Validate the fixed code
        if validate_python_code(fixed_code):
            output_path = os.path.join(output_dir, filename)
            with open(output_path, "w") as f:
                f.write(fixed_code)
            print(f"✅ {filename} fixed successfully and saved!\n")
        else:
            print(f"❌ {filename} fix failed validation. Check manually.\n")

print("🎉 All files processed! Check 'fixed_files' folder for results.\n")
