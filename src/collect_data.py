# src/collect_data.py
from git import Repo
import json
import os

def extract_fix_pairs(repo_path, out_path, max_commits=200):
    repo = Repo(repo_path)
    pairs = []
    for commit in repo.iter_commits():
        msg = commit.message.lower()
        if "fix" in msg or "bug" in msg:
            for parent in commit.parents:
                diffs = parent.diff(commit, create_patch=True)
                for d in diffs:
                    if d.b_path and d.b_path.endswith(".py"):  # only Python files
                        patch = d.diff.decode(errors="ignore")
                        pairs.append({
                            "repo": repo_path,
                            "file": d.b_path,
                            "patch": patch,
                            "commit": commit.hexsha,
                            "message": commit.message.strip()
                        })
        if len(pairs) >= max_commits:
            break
    
    # Save results in JSONL format
    with open(out_path, "w", encoding="utf-8") as f:
        for p in pairs:
            f.write(json.dumps(p) + "\n")

if __name__ == "__main__":
    # 👇 Add as many repo folders as you want under src/data/
    repos = ["requests_repo", "flask_repo"]  

    data_dir = os.path.join("data")
    os.makedirs(data_dir, exist_ok=True)

    for repo_name in repos:
        repo_path = os.path.join(data_dir, repo_name)
        out_path = os.path.join(data_dir, f"{repo_name}_fix_pairs.jsonl")

        if os.path.exists(repo_path):
            print(f"Extracting from {repo_name}...")
            extract_fix_pairs(repo_path, out_path)
            print(f"✅ Saved fix pairs to {out_path}")
        else:
            print(f"⚠️ Repo {repo_name} not found at {repo_path}. Skipping.")
