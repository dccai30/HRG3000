#!/usr/bin/env bash
# Bootstrap a local Python venv for Hyper-REsonant Garden 3000 (cloud or laptop).
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "error: python3 not found" >&2
  exit 1
fi

echo "Python: $(python3 --version)"

if [[ ! -d .venv ]]; then
  if python3 -m venv .venv 2>/dev/null; then
    echo "Created .venv with python3 -m venv"
  else
    pip3 install --user virtualenv
    # ensure user bin on PATH for this script
    export PATH="${HOME}/.local/bin:${PATH}"
    virtualenv .venv
    echo "Created .venv with virtualenv"
  fi
fi

.venv/bin/pip install -U pip
.venv/bin/pip install -e ".[dev]"

echo
echo "Ready. Examples:"
echo "  .venv/bin/python -m hrg3000 samples/mini_export --for-claude -o claude_packet"
echo "  .venv/bin/hrg3000 /path/to/instagram-export.zip --for-claude -o claude_packet"
echo "  source .venv/bin/activate   # optional; then use python / hrg3000 directly"
