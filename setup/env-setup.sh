#!/usr/bin/env bash
set -euo pipefail

# Idempotent $0-budget CPU-only VM bootstrap for muse_creation (9:16 Shorts/Reels factory)
REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOME_DIR="${HOME:-/home/antigravity}"
VENV_DIR="$HOME_DIR/.venv"
U2NETP_MODEL="$HOME_DIR/.rembg/models/u2netp/u2netp.onnx"
DEPTH_MODEL="$HOME_DIR/.models/depth-anything-v2-small/model_int8.onnx"
KOKORO_MODEL="$HOME_DIR/.models/kokoro/kokoro-v1.0.int8.onnx"
KOKORO_VOICES="$HOME_DIR/.models/kokoro/voices-v1.0.bin"

echo "[1/7] Configuring shell PATH for Python venv..."
touch "$HOME_DIR/.bashrc"
sed -i '/case \$- in/,/esac/d' "$HOME_DIR/.bashrc" 2>/dev/null || true
PATH_LINE="export PATH=\"$VENV_DIR/bin:\$PATH\""
grep -qxF "$PATH_LINE" "$HOME_DIR/.bashrc" || echo "$PATH_LINE" >> "$HOME_DIR/.bashrc"
export PATH="$VENV_DIR/bin:$PATH"

echo "[2/7] Checking system packages and fonts..."
APT_PACKAGES=(ffmpeg espeak-ng fonts-montserrat fonts-bebas-neue curl jq)
MISSING_APT=()
for pkg in "${APT_PACKAGES[@]}"; do
  if ! dpkg -s "$pkg" >/dev/null 2>&1; then
    MISSING_APT+=("$pkg")
  fi
done
if [ "${#MISSING_APT[@]}" -gt 0 ]; then
  sudo apt-get update -qq
  sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${MISSING_APT[@]}"
  fc-cache -f
fi

echo "[3/7] Setting up Python virtual environment ($VENV_DIR)..."
if [ ! -x "$VENV_DIR/bin/python" ]; then
  python3 -m venv "$VENV_DIR"
fi
if ! "$VENV_DIR/bin/python" -c "import edge_tts, faster_whisper, rembg, onnxruntime, kokoro_onnx, soundfile, PIL, numpy, scipy, requests, pydantic, googleapiclient, google_auth_oauthlib" >/dev/null 2>&1; then
  "$VENV_DIR/bin/pip" install --no-input -q --upgrade pip
  "$VENV_DIR/bin/pip" install --no-input -q \
    edge-tts \
    faster-whisper \
    'rembg[cpu]' \
    kokoro-onnx \
    soundfile \
    pillow \
    numpy \
    scipy \
    requests \
    pydantic \
    google-api-python-client \
    google-auth-oauthlib
fi

echo "[4/7] Pre-caching commercial-safe AI models (CPU INT8)..."
# IMPORTANT: Always pin rembg to u2netp (NEVER default bria-rmbg CC BY-NC 4.0)
if [ ! -s "$U2NETP_MODEL" ]; then
  "$VENV_DIR/bin/python" -c "from rembg import new_session; new_session('u2netp')"
fi
# Depth-Anything-V2-Small INT8 ONNX (Apache-2.0 — NEVER Base/Large CC-BY-NC)
if [ ! -s "$DEPTH_MODEL" ]; then
  mkdir -p "$(dirname "$DEPTH_MODEL")"
  curl -fsSL -o "$DEPTH_MODEL" "https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model_int8.onnx"
fi
# Kokoro-82M INT8 ONNX (Apache-2.0 offline multi-voice TTS)
if [ ! -s "$KOKORO_MODEL" ] || [ ! -s "$KOKORO_VOICES" ]; then
  mkdir -p "$(dirname "$KOKORO_MODEL")"
  curl -fsSL -o "$KOKORO_MODEL" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx"
  curl -fsSL -o "$KOKORO_VOICES" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin"
fi

echo "[5/7] Copying OFL fonts into assets/fonts/..."
FONTS_DST="$REPO_DIR/assets/fonts"
mkdir -p "$FONTS_DST"
[ -f "$FONTS_DST/Montserrat-Black.otf" ] || cp /usr/share/fonts/opentype/montserrat/Montserrat-Black.otf "$FONTS_DST/"
[ -f "$FONTS_DST/BebasNeue-Bold.otf" ] || cp /usr/share/fonts/opentype/bebas-neue/BebasNeue-Bold.otf "$FONTS_DST/"

echo "[6/7] SFX already in repo (assets/sfx) — skipping fetch."
echo "[7/7] Optional Remotion layer (yt_v1/)..."
if command -v npm >/dev/null && [ -f "$REPO_DIR/yt_v1/remotion_template/package-lock.json" ]; then
  (cd "$REPO_DIR/yt_v1/remotion_template" && npm ci --no-audit --no-fund) || echo "npm ci failed (optional layer)"
fi

echo "muse_creation environment ready! Test: ~/.venv/bin/python pipeline/build_series.py 1"
