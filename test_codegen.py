# test_codegen.py
# 🔧 BugSage LLM-Powered Code Fixer v2.0
# Works with Salesforce/codegen-350M-mono

from transformers import AutoTokenizer, AutoModelForCausalLM
import torch
import textwrap

print("🚀 Loading model... (this may take a few seconds)")
model_name = "Salesforce/codegen-350M-mono"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForCausalLM.from_pretrained(model_name, torch_dtype=torch.float32)
device = "cuda" if torch.cuda.is_available() else "cpu"
model.to(device)

# ---------------------------------------------
# 🧠 Define few-shot examples (teaching the model how to fix bugs)
# ---------------------------------------------
examples = textwrap.dedent("""
### Task: Fix the bugs in the following Python code.

### Example 1:
Input:
for i in range(10 print(i))
Fixed:
for i in range(10):
    print(i)

### Example 2:
Input:
if x = 5:
    print(x)
Fixed:
x = 5
if x == 5:
    print(x)

### Example 3:
Input:
while True print('hi')
Fixed:
while True:
    print('hi')

### Example 4:
Input:
def add(a b):
    return a+b
Fixed:
def add(a, b):
    return a + b

### Example 5:
Input:
print('Hello'
Fixed:
print('Hello')
""")

# ---------------------------------------------
# 🧪 Add your test buggy code samples here
# ---------------------------------------------
buggy_codes = [
    "for i in range(10 print(i))",
    "if x = 5:\n    print(x)",
    "while True print('hi')",
    "def add(a b):\n    return a+b",
    "print('Hello'"
]

# ---------------------------------------------
# ⚙️ Inference function
# ---------------------------------------------
def fix_code(buggy_code):
    prompt = examples + f"\n### Now fix this one:\n{buggy_code}\n### Fixed:\n"
    inputs = tokenizer(prompt, return_tensors="pt").to(device)
    outputs = model.generate(
        **inputs,
        max_new_tokens=150,
        temperature=0.3,
        pad_token_id=tokenizer.eos_token_id,
    )
    return tokenizer.decode(outputs[0], skip_special_tokens=True)

# ---------------------------------------------
# 🧩 Run and save results
# ---------------------------------------------
output_file = "fixed_outputs.txt"
with open(output_file, "w") as f:
    for buggy_code in buggy_codes:
        print("--------------------------------------------------")
        print("🧩 Input:\n", buggy_code)
        fixed_code = fix_code(buggy_code)
        print("✅ Fixed Output:\n", fixed_code)
        f.write(f"Input:\n{buggy_code}\n\nFixed Output:\n{fixed_code}\n\n{'-'*50}\n")

print(f"\n🎉 All outputs saved to: {output_file}")