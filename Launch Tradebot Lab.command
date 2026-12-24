#!/bin/zsh
cd "$(dirname "$0")" || exit 1
echo "=== Starting Tradebot R&D Lab (http://127.0.0.1:8788) [PAPER ONLY] ==="
PYTHONPATH=src /usr/bin/python3 -m tradebot_rd.cli dashboard --port 8788
