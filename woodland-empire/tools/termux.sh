#!/usr/bin/env bash
# Update Woodland Empire and start the local server (Termux on Android, or any Linux/macOS shell).
#   bash tools/termux.sh [port]        then open http://localhost:8090/game/ in Chrome
cd "$(dirname "$0")/.." || exit 1
echo "Updating..."
git -C .. pull --ff-only || echo "Could not update (offline?). Starting the version already on the phone."
python tools/serve.py "${1:-8090}"
