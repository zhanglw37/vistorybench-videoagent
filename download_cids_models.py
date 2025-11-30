#!/usr/bin/env python3
"""
Download all models required for CIDS evaluation using ModelScope (魔搭社区)
"""
import os
import sys
from pathlib import Path

try:
    from modelscope import snapshot_download
    print("✓ ModelScope imported successfully")
except ImportError:
    print("✗ ModelScope not installed. Installing...")
    os.system("pip install modelscope")
    from modelscope import snapshot_download
    print("✓ ModelScope installed")

# Base directory for pretrained models
PRETRAIN_DIR = Path("data/pretrain")
PRETRAIN_DIR.mkdir(parents=True, exist_ok=True)

print(f"\nDownloading models to: {PRETRAIN_DIR.absolute()}\n")

# Model configurations: (ModelScope ID, local directory name)
MODELS = [
    # 1. BERT for GroundingDINO
    {
        "name": "BERT Base Uncased (for GroundingDINO)",
        "model_id": "AI-ModelScope/bert-base-uncased",
        "local_dir": "google-bert/bert-base-uncased",
        "required": True,
    },

    # 2. CLIP
    {
        "name": "CLIP ViT-Large-Patch14",
        "model_id": "AI-ModelScope/clip-vit-large-patch14",
        "local_dir": "openai/clip-vit-large-patch14",
        "required": True,
    },

    # 3. GroundingDINO weights (需要从GitHub或其他源下载)
    # Note: GroundingDINO weights may need manual download

    # 4. FaceNet (VGGFace2)
    # Note: FaceNet weights may need manual download from official source

    # 5. AdaFace
    # Note: AdaFace weights may need manual download from official source
]

def download_model(model_config):
    """Download a model from ModelScope"""
    name = model_config["name"]
    model_id = model_config["model_id"]
    local_dir = PRETRAIN_DIR / model_config["local_dir"]

    print(f"📥 Downloading: {name}")
    print(f"   Model ID: {model_id}")
    print(f"   Target: {local_dir}")

    if local_dir.exists():
        print(f"   ⚠️  Directory already exists, checking contents...")
        # Check if directory has files
        if any(local_dir.iterdir()):
            print(f"   ✓ Model already downloaded, skipping")
            return True

    try:
        # Create parent directory
        local_dir.parent.mkdir(parents=True, exist_ok=True)

        # Download from ModelScope
        cache_dir = snapshot_download(
            model_id,
            cache_dir=str(local_dir.parent),
            revision='master'
        )

        # ModelScope downloads to a cache dir, we need to move/symlink it
        # For simplicity, let's just note the cache location
        print(f"   ✓ Downloaded to cache: {cache_dir}")

        # Create a symlink or copy
        if not local_dir.exists():
            # Try to symlink
            try:
                local_dir.symlink_to(cache_dir)
                print(f"   ✓ Created symlink: {local_dir} -> {cache_dir}")
            except:
                # If symlink fails, try copying
                import shutil
                shutil.copytree(cache_dir, local_dir)
                print(f"   ✓ Copied to: {local_dir}")

        print(f"   ✅ {name} downloaded successfully\n")
        return True

    except Exception as e:
        print(f"   ✗ Failed to download {name}: {e}\n")
        if model_config.get("required", False):
            print(f"   ⚠️  This is a required model for CIDS evaluation")
        return False

def download_manual_models():
    """Instructions for manually downloading models not available on ModelScope"""
    print("\n" + "="*80)
    print("📋 MANUAL DOWNLOAD REQUIRED FOR SOME MODELS")
    print("="*80)

    manual_downloads = [
        {
            "name": "GroundingDINO Weights",
            "url": "https://github.com/IDEA-Research/GroundingDINO/releases/download/v0.1.0-alpha/groundingdino_swint_ogc.pth",
            "target": "data/pretrain/groundingdino/weights/groundingdino_swint_ogc.pth",
            "commands": [
                "mkdir -p data/pretrain/groundingdino/weights",
                "cd data/pretrain/groundingdino/weights",
                "wget https://github.com/IDEA-Research/GroundingDINO/releases/download/v0.1.0-alpha/groundingdino_swint_ogc.pth",
            ]
        },
        {
            "name": "FaceNet VGGFace2 Weights",
            "url": "https://drive.google.com/uc?id=12DYdlLesBl3Kk51EtJsyPS8qA7fErWDX",
            "target": "data/pretrain/facenet/20180402-114759-vggface2.pt",
            "note": "This requires downloading from Google Drive. Alternative: use gdown library",
            "commands": [
                "mkdir -p data/pretrain/facenet",
                "# Install gdown: pip install gdown",
                "# Download: gdown 12DYdlLesBl3Kk51EtJsyPS8qA7fErWDX -O data/pretrain/facenet/20180402-114759-vggface2.pt",
            ]
        },
        {
            "name": "AdaFace WebFace12M Weights",
            "url": "https://github.com/mk-minchul/AdaFace/releases/download/v1.0/adaface_ir101_webface12m.ckpt",
            "target": "data/pretrain/adaface/adaface_ir101_webface12m.ckpt",
            "commands": [
                "mkdir -p data/pretrain/adaface",
                "cd data/pretrain/adaface",
                "wget https://github.com/mk-minchul/AdaFace/releases/download/v1.0/adaface_ir101_webface12m.ckpt",
            ]
        },
        {
            "name": "InsightFace ArcFace (antelopev2)",
            "note": "This should auto-download when you first run CIDS, but if it fails:",
            "commands": [
                "# The model will be downloaded to:",
                "# data/pretrain/insightface/models/antelopev2/",
                "# If auto-download fails, you may need to manually download from:",
                "# https://github.com/deepinsight/insightface/releases/download/v0.7/buffalo_l.zip",
            ]
        }
    ]

    for i, item in enumerate(manual_downloads, 1):
        print(f"\n{i}. {item['name']}")
        if 'url' in item:
            print(f"   URL: {item['url']}")
        if 'target' in item:
            print(f"   Target: {item['target']}")
        if 'note' in item:
            print(f"   Note: {item['note']}")
        if 'commands' in item:
            print(f"   Commands:")
            for cmd in item['commands']:
                print(f"      {cmd}")

    print("\n" + "="*80)

def main():
    print("="*80)
    print("CIDS Model Downloader (使用ModelScope镜像)")
    print("="*80)

    success_count = 0
    total_count = len(MODELS)

    # Download models from ModelScope
    for model_config in MODELS:
        if download_model(model_config):
            success_count += 1

    print("\n" + "="*80)
    print(f"📊 DOWNLOAD SUMMARY")
    print("="*80)
    print(f"Successfully downloaded: {success_count}/{total_count} models from ModelScope")

    # Show manual download instructions
    download_manual_models()

    print("\n" + "="*80)
    print("✨ NEXT STEPS")
    print("="*80)
    print("1. Follow the manual download instructions above for remaining models")
    print("2. After downloading all models, run the test script:")
    print("   python test_cids_models.py")
    print("3. Once all models load successfully, run CIDS evaluation:")
    print("   python bench_run.py --method vimax_camel --mode nanobanana \\")
    print("     --language en --timestamp 20251130_022715 --metrics cids")
    print("="*80)

if __name__ == "__main__":
    main()
