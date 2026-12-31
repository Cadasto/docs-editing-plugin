#!/usr/bin/env bash
# Graceful entry point for the repo validator (scripts/validate.py).
#
#   - Python 3.11+ found -> run the validator and propagate its exit code.
#   - none found         -> print a WARNING and exit 0, so a missing or old interpreter never
#                           blocks a contributor. CI pins Python and runs validate.py itself,
#                           and `claude plugin validate .` covers the basics without Python.
#
# macOS ships Python 3.9 as /usr/bin/python3, so the first python3 on PATH may be too old.
set -u

here="$(cd "$(dirname "$0")" && pwd)"

for py in python3 python3.15 python3.14 python3.13 python3.12 python3.11 python; do
  if command -v "$py" >/dev/null 2>&1 &&
     "$py" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)' 2>/dev/null; then
    exec "$py" "$here/validate.py" "$@"
  fi
done

echo "WARNING: no Python 3.11 or newer on PATH; skipping the full validation." >&2
echo "         To run it, install one (brew install python, apt-get install python3)," >&2
echo "         or run 'claude plugin validate .' (no Python needed)." >&2
exit 0
