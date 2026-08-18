#!/bin/zsh

cd "$(dirname "$0")"

python3 run_pipeline.py

echo
echo "Press Enter to close..."
read