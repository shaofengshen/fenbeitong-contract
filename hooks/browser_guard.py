#!/usr/bin/env python3
"""Conservative browser-action confirmation hooks for Codex and Claude Code.

The guard is intentionally generic: it contains no site-, company-, or
workflow-specific rules. Matched browser actions that can change page state
are referred to the user for confirmation.

Protocols:
- Claude Code PreToolUse: return permissionDecision "ask".
- Codex PermissionRequest: stay silent so Codex keeps its native approval UI.
"""
from __future__ import annotations

import json
import sys
from typing import Any, Dict, Optional

GUARDED_SUFFIXES = ("__click", "__press_key", "__evaluate_script")
CODEX_PERMISSION_REQUEST = "--codex-permission-request" in sys.argv[1:]

REASONS = {
    "__click": "Confirm the click target and its intended effect before continuing.",
    "__press_key": "Confirm that this key press will not submit or alter page state unexpectedly.",
    "__evaluate_script": "Confirm that running browser script is intended and safe for this page.",
}
DEFAULT_REASON = "Confirm this browser action before continuing."


def load_payload() -> Dict[str, Any]:
    raw = sys.stdin.read()
    if not raw.strip():
        return {}
    payload = json.loads(raw)
    return payload if isinstance(payload, dict) else {}


def guarded_suffix(tool_name: str) -> Optional[str]:
    for suffix in GUARDED_SUFFIXES:
        if tool_name.endswith(suffix):
            return suffix
    return None


def emit_claude_ask(reason: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=True))


def main() -> int:
    try:
        payload = load_payload()
    except (json.JSONDecodeError, OSError, UnicodeError):
        # In Codex mode, silence preserves the native approval flow. In Claude
        # Code mode, malformed input fails closed by asking the user.
        if not CODEX_PERMISSION_REQUEST:
            emit_claude_ask("Hook input could not be read; confirm this browser action manually.")
        return 0

    tool_name = str(payload.get("tool_name") or "")
    suffix = guarded_suffix(tool_name)
    if suffix is None:
        return 0

    # Codex treats no hook decision as "continue through native approval".
    if CODEX_PERMISSION_REQUEST:
        return 0

    emit_claude_ask(REASONS.get(suffix, DEFAULT_REASON))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
