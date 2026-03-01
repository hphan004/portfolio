#!/bin/bash
set -euo pipefail

# Only run in remote (Claude Code on the web) environments
if [ "${CLAUDE_CODE_REMOTE:-}" != "true" ]; then
  exit 0
fi

echo "Session start hook running for portfolio project..."

# No dependency installation needed yet — this project has no build dependencies.
# When a package manager is added (e.g. npm, pip), install dependencies here.
# Example:
#   npm install
#   pip install -r requirements.txt

echo "Session start hook complete."
