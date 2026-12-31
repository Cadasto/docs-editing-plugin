#!/usr/bin/env bash
# Shared by the hook scripts; sourced, never run on its own. Works on bash 3.2 (macOS).

# json_escape TEXT: escape TEXT for use inside a JSON string. Parameter expansion only, so
# there is no jq or python dependency and no BSD/GNU sed difference.
json_escape() {
  local s="$1"
  s="${s//\\/\\\\}"
  s="${s//\"/\\\"}"
  s="${s//$'\n'/\\n}"
  s="${s//$'\r'/\\r}"
  s="${s//$'\t'/\\t}"
  # JSON forbids the remaining control characters; none carries meaning in this text.
  printf '%s' "$s" | LC_ALL=C tr -d '\000-\037'
}

# emit_context EVENT TEXT: hand TEXT to the model in the shape the running host reads.
# Plain stdout is not enough: Claude Code passes it to the model on SessionStart but not on
# PostToolUse, and Cursor documents only a JSON `additional_context` field.
#   Claude Code  https://code.claude.com/docs/en/hooks
#   Cursor       https://docs.grok.com/build/agents-window/hooks
emit_context() {
  local text
  text="$(json_escape "$2")"
  if [ -n "${CURSOR_PLUGIN_ROOT:-}" ]; then
    printf '{"additional_context":"%s"}\n' "$text"
  else
    printf '{"hookSpecificOutput":{"hookEventName":"%s","additionalContext":"%s"}}\n' "$1" "$text"
  fi
}
