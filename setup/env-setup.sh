#!/usr/bin/env bash
# Fresh-VM setup for muse_creation (idempotent)
set -e
sudo apt-get update -y && sudo apt-get install -y ffmpeg python3-venv fonts-dejavu || true
python3 -m venv ~/.venv
~/.venv/bin/pip install -U pip
~/.venv/bin/pip install kokoro-onnx faster-whisper soundfile numpy scipy pillow
mkdir -p ~/.models/kokoro
cd ~/.models/kokoro
[ -f kokoro-v1.0.int8.onnx ] || curl -L -o kokoro-v1.0.int8.onnx https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.int8.onnx
[ -f voices-v1.0.bin ] || curl -L -o voices-v1.0.bin https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
echo "Setup done. Test: ~/.venv/bin/python pipeline/build_series.py 1"
