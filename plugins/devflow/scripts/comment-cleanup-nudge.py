#!/usr/bin/env python3
"""Nudge Claude to run the comment-cleanup skill before handing over code changes.

Modes:
  track  - PostToolUse(Edit|Write|NotebookEdit): remember code files where this session wrote comment lines.
  stop   - Stop: if any were remembered, block the stop once and ask Claude to run comment-cleanup.
"""
import json
import os
import re
import sys

STATE_DIR = os.path.expanduser("~/.claude/state/devflow-comment-cleanup")

CODE_EXT = {
    ".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx", ".cs", ".py", ".pyi", ".qml",
    ".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx", ".astro", ".vue", ".svelte",
    ".java", ".kt", ".go", ".rs", ".rb", ".php", ".swift", ".sh", ".bash", ".sql",
    ".cmake", ".thrift", ".proto", ".ipynb",
}
CODE_NAMES = {"CMakeLists.txt", "Makefile", "Dockerfile"}

PREPROCESSOR = r"#\s*(include|define|if|ifdef|ifndef|else|elif|endif|pragma(?! warning disable)|undef|region|endregion|error|warning|line)\b"
COMMENT_START = re.compile(r"^\s*(//|/\*|\*(?!\*?/)|\"\"\"|'''|<!--|(?!" + PREPROCESSOR + r")#(?!!))")
TRAILING = re.compile(r"\S.*\s(//|#)\s+\S")


def state_path(session_id):
    safe = re.sub(r"[^A-Za-z0-9_-]", "_", session_id or "default")
    return os.path.join(STATE_DIR, safe + ".json")


def load(session_id):
    try:
        with open(state_path(session_id)) as f:
            return json.load(f)
    except (OSError, ValueError):
        return []


def save(session_id, files):
    os.makedirs(STATE_DIR, exist_ok=True)
    with open(state_path(session_id), "w") as f:
        json.dump(files, f)


def is_code(path):
    name = os.path.basename(path)
    return name in CODE_NAMES or os.path.splitext(name)[1].lower() in CODE_EXT


def added_lines(tool_input):
    if "content" in tool_input:
        return tool_input["content"].splitlines()
    if "new_source" in tool_input:
        return tool_input["new_source"].splitlines()
    old = set(tool_input.get("old_string", "").splitlines())
    return [l for l in tool_input.get("new_string", "").splitlines() if l not in old]


def track(data):
    tool_input = data.get("tool_input") or {}
    path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not path or not is_code(path):
        return
    if not any(COMMENT_START.search(l) or TRAILING.search(l) for l in added_lines(tool_input)):
        return
    files = load(data.get("session_id"))
    if path not in files:
        files.append(path)
        save(data.get("session_id"), files)


def stop(data):
    session_id = data.get("session_id")
    files = load(session_id)
    if not files:
        return
    save(session_id, [])
    reason = (
        "Code edited in this session adds or changes comments:\n"
        + "\n".join(f"- {p}" for p in sorted(files)) + "\n"
        "Before handing over, run the devflow:comment-cleanup skill on these changes "
        "(excuses -> fix or raise, explanations -> remove, docs -> repo pattern). "
        "If you already did, or the comments aren't yours, say so in one line and stop."
    )
    print(json.dumps({"decision": "block", "reason": reason}))


def main():
    try:
        data = json.load(sys.stdin)
    except ValueError:
        return
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    try:
        if mode == "track":
            track(data)
        elif mode == "stop":
            stop(data)
    except Exception as e:  # never break the session because of this hook
        print(f"comment-cleanup-nudge: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
