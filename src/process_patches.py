import json
import re

def parse_patch(patch_text):
    buggy, fixed = [], []
    for line in patch_text.splitlines():
        if line.startswith('-') and not line.startswith('---'):
            buggy.append(line[1:])
        elif line.startswith('+') and not line.startswith('+++'):
            fixed.append(line[1:])
    return "\n".join(buggy), "\n".join(fixed)

def process_jsonl(in_path, out_path):
    with open(in_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    with open(out_path, "w", encoding="utf-8") as out:
        for line in lines:
            data = json.loads(line)
            buggy, fixed = parse_patch(data["patch"])
            if buggy.strip() and fixed.strip():
                out_obj = {
                    "input": buggy,
                    "output": fixed + "\nExplanation: " + data["message"]
                }
                out.write(json.dumps(out_obj) + "\n")

if __name__ == "__main__":
    # Process both datasets
    process_jsonl("data/requests_repo_fix_pairs.jsonl", "data/requests_clean.jsonl")
    process_jsonl("data/flask_repo_fix_pairs.jsonl", "data/flask_clean.jsonl")
    print("✅ Cleaned datasets saved in data/")
