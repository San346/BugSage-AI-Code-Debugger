# diff_viewer.py
# Provide unified diff text and a simple statistics summary.

import difflib

def unified_diff_text(orig: str, fixed: str) -> str:
    diff = difflib.unified_diff(
        orig.splitlines(),
        fixed.splitlines(),
        fromfile="Buggy",
        tofile="Fixed",
        lineterm=""
    )
    return "\n".join(diff)

def simple_stats(orig: str, fixed: str) -> dict:
    o_lines = orig.splitlines()
    f_lines = fixed.splitlines()
    changed = sum(1 for a, b in zip(o_lines, f_lines) if a != b) + abs(len(o_lines)-len(f_lines))
    return {"orig_lines": len(o_lines), "fixed_lines": len(f_lines), "lines_changed": changed}
