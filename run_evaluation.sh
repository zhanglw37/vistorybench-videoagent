#!/bin/bash

# ViStoryBench Evaluation Script for Mac (CPU-only)
# This script sets up and runs evaluation for your generated videos

set -e  # Exit on error

echo "=== ViStoryBench Evaluation Setup ==="
echo ""

# Configuration
METHOD_NAME="vimax_camel"
MODE_NAME="nanobanana"
LANGUAGE="en"
TIMESTAMP="20251130_022715"
STORY_ID="01"

# Check if conda environment exists
if conda env list | grep -q "vistorybench"; then
    echo "✓ vistorybench environment found"
else
    echo "✗ vistorybench environment not found"
    echo "Creating vistorybench environment..."
    conda create -n vistorybench python=3.11 -y
fi

echo ""
echo "Activating vistorybench environment..."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate vistorybench

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install torch==2.2.1 torchvision==0.17.1 torchaudio==2.2.1 --quiet
pip install -r requirements.txt --quiet

echo ""
echo "=== Step 1: Videos already organized ✓ ==="
echo "Location: data/outputs/${METHOD_NAME}/${MODE_NAME}/${LANGUAGE}/${TIMESTAMP}/shots/${STORY_ID}/"

# Extract first frames
echo ""
echo "=== Step 2: Extracting first frames ==="
python extract_first_frames.py

# Run evaluation
echo ""
echo "=== Step 3: Running evaluation ==="
echo "Note: Running on CPU - this may take a while"
echo ""

# Run only metrics that work well on CPU and don't need reference images
echo "Running aesthetic evaluation..."
python bench_run.py \
  --method ${METHOD_NAME} \
  --mode ${MODE_NAME} \
  --language ${LANGUAGE} \
  --timestamp ${TIMESTAMP} \
  --metrics aesthetic \
  || echo "Aesthetic evaluation failed"

echo ""
echo "Running diversity evaluation (Inception Score)..."
python bench_run.py \
  --method ${METHOD_NAME} \
  --mode ${MODE_NAME} \
  --language ${LANGUAGE} \
  --timestamp ${TIMESTAMP} \
  --metrics diversity \
  || echo "Diversity evaluation failed"

echo ""
echo "=== Evaluation Complete ==="
echo "Results saved to: data/bench_results/${METHOD_NAME}/${MODE_NAME}/${LANGUAGE}/${TIMESTAMP}/"
echo ""
echo "To view results:"
echo "  cat data/bench_results/${METHOD_NAME}/${MODE_NAME}/${LANGUAGE}/${TIMESTAMP}/summary.json"
