#!/bin/bash
# Download all CIDS-related models from ModelScope for AutoDL
# Project root should be at /root/autodl-tmp/<project-name>

set -e

echo "=========================================="
echo "🚀 Downloading CIDS Models from ModelScope"
echo "=========================================="
echo ""

# Get script directory and project root
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

# For AutoDL, models will be saved under project root
MODEL_DIR="${PROJECT_ROOT}/vistorybench/data/pretrain"
mkdir -p "$MODEL_DIR"

echo "📂 Project root: $PROJECT_ROOT"
echo "📂 Model directory: $MODEL_DIR"
echo ""

# Set ModelScope mirror (faster in China)
export HF_ENDPOINT=https://hf-mirror.com

# Install required packages
echo "📦 Installing required Python packages..."
pip install -q modelscope huggingface_hub

echo ""
echo "=========================================="
echo "1️⃣  Downloading CLIP Model"
echo "=========================================="
CLIP_DIR="${MODEL_DIR}/openai/clip-vit-large-patch14"
mkdir -p "$CLIP_DIR"

if [ -f "${CLIP_DIR}/pytorch_model.bin" ] || [ -f "${CLIP_DIR}/model.safetensors" ]; then
    echo "✅ CLIP already downloaded"
else
    echo "⬇️  Downloading from ModelScope..."
    python -c "
from modelscope import snapshot_download
snapshot_download(
    'AI-ModelScope/clip-vit-large-patch14',
    cache_dir='${MODEL_DIR}',
    local_dir='${CLIP_DIR}',
    local_dir_use_symlinks=False
)
print('✅ CLIP downloaded')
"
fi

echo ""
echo "=========================================="
echo "2️⃣  Downloading GroundingDINO Weights"
echo "=========================================="
GDINO_DIR="${MODEL_DIR}/groundingdino/weights"
mkdir -p "$GDINO_DIR"

if [ -f "${GDINO_DIR}/groundingdino_swint_ogc.pth" ]; then
    echo "✅ GroundingDINO already downloaded"
else
    echo "⬇️  Downloading from GitHub..."
    wget -q --show-progress -O "${GDINO_DIR}/groundingdino_swint_ogc.pth" \
        https://github.com/IDEA-Research/GroundingDINO/releases/download/v0.1.0-alpha/groundingdino_swint_ogc.pth || \
    wget -q --show-progress -O "${GDINO_DIR}/groundingdino_swint_ogc.pth" \
        https://huggingface.co/ShilongLiu/GroundingDINO/resolve/main/groundingdino_swint_ogc.pth
    echo "✅ GroundingDINO downloaded"
fi

echo ""
echo "=========================================="
echo "3️⃣  Downloading InsightFace/ArcFace (antelopev2)"
echo "=========================================="
ARCFACE_DIR="${MODEL_DIR}/insightface/models/antelopev2"
mkdir -p "$ARCFACE_DIR"

if [ -f "${ARCFACE_DIR}/glintr100.onnx" ]; then
    echo "✅ InsightFace already downloaded"
else
    echo "⬇️  Downloading from ModelScope..."
    python -c "
from modelscope import snapshot_download
import shutil
import os

# Download to temp location
temp_dir = snapshot_download(
    'iic/cv_resnet_face-recognition_arcface_retina',
    cache_dir='${MODEL_DIR}/temp_insightface'
)

# InsightFace antelopev2 requires specific structure
# We'll download and let InsightFace auto-setup on first run
print('✅ InsightFace base downloaded (will auto-complete on first run)')
"

    # Alternative: Direct download from InsightFace
    echo "⬇️  Downloading antelopev2 model pack..."
    python -c "
import insightface
from insightface.app import FaceAnalysis
import os

os.makedirs('${ARCFACE_DIR}', exist_ok=True)
app = FaceAnalysis(
    root='${MODEL_DIR}/insightface',
    name='antelopev2',
    providers=['CPUExecutionProvider']
)
# This will auto-download the model
app.prepare(ctx_id=-1, det_thresh=0.5)
print('✅ InsightFace antelopev2 downloaded and verified')
"
fi

echo ""
echo "=========================================="
echo "4️⃣  Downloading FaceNet Weights"
echo "=========================================="
FACENET_DIR="${MODEL_DIR}/facenet"
mkdir -p "$FACENET_DIR"

if [ -f "${FACENET_DIR}/20180402-114759-vggface2.pt" ]; then
    echo "✅ FaceNet already downloaded"
else
    echo "⬇️  Downloading from ModelScope..."
    python -c "
from modelscope.hub.file_download import model_file_download
import os

# Try ModelScope first, fallback to Google Drive
try:
    # FaceNet VGGFace2 from ModelScope
    file_path = model_file_download(
        model_id='Cherrytest/facenet-vggface2',
        file_path='20180402-114759-vggface2.pt',
        cache_dir='${FACENET_DIR}'
    )
    print('✅ FaceNet downloaded from ModelScope')
except Exception as e:
    print(f'⚠️  ModelScope failed: {e}')
    print('⬇️  Trying Google Drive...')
    import gdown
    gdown.download(
        'https://drive.google.com/uc?id=12DYdlLesBl3Kk51EtJsyPS8qA7fErWDX',
        '${FACENET_DIR}/20180402-114759-vggface2.pt',
        quiet=False
    )
    print('✅ FaceNet downloaded from Google Drive')
"
fi

echo ""
echo "=========================================="
echo "5️⃣  Downloading AdaFace Weights"
echo "=========================================="
ADAFACE_DIR="${MODEL_DIR}/adaface"
mkdir -p "$ADAFACE_DIR"

if [ -f "${ADAFACE_DIR}/adaface_ir101_webface12m.ckpt" ]; then
    echo "✅ AdaFace already downloaded"
else
    echo "⬇️  Downloading from GitHub..."
    wget -q --show-progress -O "${ADAFACE_DIR}/adaface_ir101_webface12m.ckpt" \
        https://github.com/mk-minchul/AdaFace/releases/download/v1.0/adaface_ir101_webface12m.ckpt
    echo "✅ AdaFace downloaded"
fi

echo ""
echo "=========================================="
echo "✨ Download Complete!"
echo "=========================================="
echo ""
echo "📊 Model locations:"
echo "  ✅ CLIP:         ${CLIP_DIR}"
echo "  ✅ GroundingDINO: ${GDINO_DIR}"
echo "  ✅ InsightFace:  ${MODEL_DIR}/insightface"
echo "  ✅ FaceNet:      ${FACENET_DIR}"
echo "  ✅ AdaFace:      ${ADAFACE_DIR}"
echo ""
echo "🔧 Next steps:"
echo "  1. Verify models: cd vistorybench && python -c 'from vistorybench.bench.content.cids_evaluator import CIDSEvaluator; print(\"Models OK\")'"
echo "  2. Run benchmark: cd vistorybench && python bench_run.py --config config.yaml"
echo ""
echo "=========================================="
