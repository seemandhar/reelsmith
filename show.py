#!/usr/bin/env python3
"""Pretty-print `claude -p --output-format stream-json` from stdin for the tmux window."""
import json
import sys

for line in sys.stdin:
    try:
        ev = json.loads(line)
    except ValueError:
        print(line, end="")
        continue
    t = ev.get("type")
    if t == "assistant":
        for c in ev.get("message", {}).get("content", []):
            if c.get("type") == "text" and c.get("text", "").strip():
                print("\n" + c["text"].strip())
            elif c.get("type") == "tool_use":
                inp = c.get("input", {})
                arg = inp.get("command") or inp.get("file_path") or inp.get("query") or inp.get("url") or ""
                print(f"  → {c.get('name')}: {str(arg).splitlines()[0][:160] if arg else ''}")
    elif t == "result":
        print(f"\n=== result: {ev.get('subtype')}  turns={ev.get('num_turns')}  "
              f"time={ev.get('duration_ms', 0) / 60000:.1f} min ===")
    sys.stdout.flush()
