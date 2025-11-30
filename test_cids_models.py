#!/usr/bin/env python3
"""Test CIDS model loading to verify all models are downloaded correctly"""
import yaml
import torch
import sys
import os

print("="*80)
print("CIDS Model Test Script")
print("="*80)

# Load config
with open('config.yaml') as f:
    config = yaml.safe_load(f)

device = config.get('core', {}).get('runtime', {}).get('device', 'cpu')
print(f"\n📍 Environment:")
print(f"   Device: {device}")
print(f"   CUDA available: {torch.cuda.is_available()}")
print(f"   PyTorch version: {torch.__version__}")
print()

# Try to import CIDS evaluator
try:
    from vistorybench.bench.content.cids_evaluator import CIDSEvaluator
    print("✓ CIDS evaluator module imported successfully")
except Exception as e:
    print(f"✗ Failed to import CIDS evaluator: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Try to initialize CIDS evaluator
print("\n" + "="*80)
print("Initializing CIDS Evaluator...")
print("="*80)
print()

try:
    # Temporarily capture stdout to see model loading messages
    import io
    import contextlib

    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        evaluator = CIDSEvaluator(
            config=config,
            timestamp='20251130_test',
            mode='nanobanana',
            language='en',
            outputs_timestamp='20251130_022715'
        )

    # Print captured output
    output = f.getvalue()
    if output:
        print(output)

    print("✓ CIDS evaluator initialized successfully\n")
except Exception as e:
    print(f"✗ Failed to initialize CIDS evaluator: {e}\n")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Check model loading status
print("="*80)
print("Model Loading Status:")
print("="*80)

models = [
    ("GroundingDINO", evaluator.dino),
    ("CLIP", evaluator.clip),
    ("ArcFace (InsightFace)", evaluator.arcface),
    ("FaceNet", evaluator.facenet),
    ("AdaFace", evaluator.adaface),
    ("Face Helper", evaluator.face_helper),
]

loaded_count = 0
failed_models = []

for name, model in models:
    if model is not None:
        print(f"✅ {name:25s} - Loaded")
        loaded_count += 1
    else:
        print(f"❌ {name:25s} - Failed")
        failed_models.append(name)

print("="*80)
print(f"\n📊 Summary: {loaded_count}/6 models loaded successfully")

if loaded_count == 6:
    print("\n🎉 SUCCESS! All CIDS models loaded correctly!")
    print("\nYou can now run CIDS evaluation:")
    print("   python bench_run.py --method vimax_camel --mode nanobanana \\")
    print("     --language en --timestamp 20251130_022715 --metrics cids")
    print("="*80)
    sys.exit(0)
else:
    print(f"\n⚠️  WARNING: {6 - loaded_count} model(s) failed to load")
    print("\nFailed models:")
    for name in failed_models:
        print(f"   - {name}")

    print("\n💡 Troubleshooting:")
    print("   1. Check if model files exist in data/pretrain/")
    print("   2. Verify file paths in CIDS evaluator configuration")
    print("   3. Check the error messages above for specific issues")

    # Provide specific hints based on failed models
    if "GroundingDINO" in failed_models:
        print("\n   GroundingDINO requirements:")
        print("      - data/pretrain/google-bert/bert-base-uncased/")
        print("      - data/pretrain/groundingdino/weights/groundingdino_swint_ogc.pth")

    if "CLIP" in failed_models:
        print("\n   CLIP requirements:")
        print("      - data/pretrain/openai/clip-vit-large-patch14/")

    if "ArcFace" in failed_models or "InsightFace" in str(failed_models):
        print("\n   ArcFace/InsightFace requirements:")
        print("      - data/pretrain/insightface/models/antelopev2/")

    if "FaceNet" in failed_models:
        print("\n   FaceNet requirements:")
        print("      - data/pretrain/facenet/20180402-114759-vggface2.pt")

    if "AdaFace" in failed_models:
        print("\n   AdaFace requirements:")
        print("      - data/pretrain/adaface/adaface_ir101_webface12m.ckpt")

    print("\n" + "="*80)
    sys.exit(1)
