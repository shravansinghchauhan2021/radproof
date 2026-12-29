#!/bin/sh
# Runs the Kaggle CLI with the key from .env, without printing it.  Usage: sh kaggle/k.sh kernels status <name>
cd "$(dirname "$0")/.."
KAGGLE_API_TOKEN="$(sed -n 's/^KAGGLE_API_TOKEN=//p' .env | tr -d '\r" ')" PYTHONUTF8=1 "${KAGGLE:-kaggle}" "$@"
