#!/usr/bin/env bash
# Качает чужие бинарники, которые намеренно НЕ хранятся в репозитории.
set -euo pipefail
cd "$(dirname "$0")"

echo "[setup] datspike AltServer (x86_64)..."
mkdir -p datspike
curl -fL -o datspike/AltServer-x86_64 \
  https://github.com/datspike/AltServer-Linux/releases/download/v0.1.1/AltServer-x86_64
chmod +x datspike/AltServer-x86_64

echo "[setup] netmuxd..."
curl -fL -o netmuxd.tar.gz \
  https://github.com/jkcoxson/netmuxd/releases/download/v0.4.4/netmuxd-x86_64-unknown-linux-gnu.tar.gz
tar xf netmuxd.tar.gz && chmod +x netmuxd && rm -f netmuxd.tar.gz

echo "[setup] Chimera 1.6.5 IPA..."
curl -fL -o chimera-1.6.5.ipa \
  https://github.com/coolstar/electra-ipas/raw/master/chimera/1.6.5-12.2-12.5.ipa

echo "[setup] Python venv + Anisette.py (для v1-сервера)..."
python3 -m venv anienv
./anienv/bin/pip install -q anisette

echo "[setup] готово."
