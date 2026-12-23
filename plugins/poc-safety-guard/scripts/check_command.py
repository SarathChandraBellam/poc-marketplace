#!/usr/bin/env python3
"""PreToolUse hook: ask the user before a risky Bash command runs.

Reads the hook event as JSON on stdin. Prints an "ask" decision when a rule
matches, and prints nothing otherwise, so normal permission rules apply.
This is a pattern check to catch accidents, not a security boundary.
"""
import json
import re
import sys

# Arguments of the same command: stop at a separator.
ARGS = r"[^;&|\n]*"

RULES = [
    (rf"\brm\b(?={ARGS}\s(-[a-zA-Z]*[rR]|--recursive))(?={ARGS}\s(-[a-zA-Z]*f|--force))",
     "deletes files recursively without confirmation"),
    (rf"\bgit\b{ARGS}\spush\b{ARGS}\s(--force(?!-with-lease)|-[a-zA-Z]*f\b)",
     "force-pushes and can overwrite remote commits"),
    (rf"\bgit\b{ARGS}\sreset\b{ARGS}\s--hard\b", "discards uncommitted changes"),
    (rf"\b(curl|wget)\b{ARGS}\|\s*(sudo\s+)?(ba|z)?sh\b", "runs a downloaded script without review"),
    (rf"\bchmod\b{ARGS}\s0?777\b", "makes files writable by every user"),
]


def find_risk(command):
    """Return the reason the command is risky, or None."""
    for pattern, reason in RULES:
        if re.search(pattern, command):
            return reason
    return None


def main():
    event = json.load(sys.stdin)
    reason = find_risk(event.get("tool_input", {}).get("command", ""))
    if reason:
        print(json.dumps({
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "ask",
                "permissionDecisionReason": f"poc-safety-guard: this command {reason}.",
            }
        }))


if __name__ == "__main__":
    main()
