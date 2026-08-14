\n"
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