#!/bin/bash
# Download remaining CIDS models

set -e
cd "$(dirname "$0")"

echo "=========================================="
echo "Downloading Remaining CIDS Models"
echo "=========================================="
echo ""

# 1. GroundingDINO weights
echo "1. Downloading GroundingDINO weights..."
mkdir -p data/pretrain/groundingdino/weights
if [ -f "data/pretrain/groundingdino/weights/groundingdino_swint_ogc.pth" ]; then
    echo "   ✓ Already downloaded"
else
    echo "   Downloading from GitHub..."
    wget -O data/pretrain/groundingdino/weights/groundingdino_swint_ogc.pth \
        https://github.com/IDEA-Research/GroundingDINO/releases/download/v0.1.0-alpha/groundingdino_swint_ogc.pth
    echo "   ✓ Downloaded"
fi
echo ""

# 2. AdaFace weights
echo "2. Downloading AdaFace weights..."
mkdir -p data/pretrain/adaface
if [ -f "data/pretrain/adaface/adaface_ir101_webface12m.ckpt" ]; then
    echo "   ✓ Already downloaded"
else
    echo "   Downloading from GitHub..."
    wget -O data/pretrain/adaface/adaface_ir101_webface12m.ckpt \
        https://github.com/mk-minchul/AdaFace/releases/download/v1.0/adaface_ir101_webface12m.ckpt
    echo "   ✓ Downloaded"
fi
echo ""

# 3. FaceNet weights (requires gdown for Google Drive)
echo "3. Downloading FaceNet weights..."
mkdir -p data/pretrain/facenet
if [ -f "data/pretrain/facenet/20180402-114759-vggface2.pt" ]; then
    echo "   ✓ Already downloaded"
else
    echo "   Checking if gdown is installed..."
    if ! command -v gdown &> /dev/null; then
        echo "   Installing gdown..."
        pip install gdown
    fi
    echo "   Downloading from Google Drive..."
    gdown 12DYdlLesBl3Kk51EtJsyPS8qA7fErWDX -O data/pretrain/facenet/20180402-114759-vggface2.pt
    echo "   ✓ Downloaded"
fi
echo ""

# 4. InsightFace/ArcFace (auto-downloads on first use, but we can pre-download)
echo "4. InsightFace/ArcFace models..."
echo "   ℹ️  This model auto-downloads when first used."
echo "   If you want to pre-download, you can run:"
echo "   python -c 'import insightface; app = insightface.app.FaceAnalysis(root=\"data/pretrain/insightface\", name=\"antelopev2\"); app.prepare(ctx_id=-1)'"
echo ""

echo "=========================================="
echo "✨ Download Summary"
echo "=========================================="
echo "✅ GroundingDINO: data/pretrain/groundingdino/weights/groundingdino_swint_ogc.pth"
echo "✅ AdaFace: data/pretrain/adaface/adaface_ir101_webface12m.ckpt"
echo "✅ FaceNet: data/pretrain/facenet/20180402-114759-vggface2.pt"
echo "ℹ️  InsightFace: Will auto-download on first CIDS run"
echo ""
echo "Run 'python test_cids_models.py' to verify all models load correctly"
echo "=========================================="
