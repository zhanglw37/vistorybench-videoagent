#!/usr/bin/env python3
"""
Quick setup checker for vistorybench evaluation.
"""

import sys
from pathlib import Path

def check_module(module_name):
    """Check if a module is available."""
    try:
        __import__(module_name)
        return True
    except ImportError:
        return False

def main():
    print("=== ViStoryBench Setup Checker ===\n")

    # Check Python version
    print(f"Python version: {sys.version}")
    print()

    # Check required modules
    modules = {
        'torch': 'PyTorch',
        'torchvision': 'TorchVision',
        'cv2': 'OpenCV (opencv-python)',
        'PIL': 'Pillow',
        'transformers': 'Transformers',
        'numpy': 'NumPy',
        'pandas': 'Pandas',
    }

    print("Checking required modules:")
    all_ok = True
    for module, name in modules.items():
        if check_module(module):
            print(f"  ✓ {name}")
        else:
            print(f"  ✗ {name} - NOT FOUND")
            all_ok = False

    print()

    # Check video files
    video_dir = Path("data/outputs/vimax_camel/nanobanana/en/20251130_022715/shots/01")
    if video_dir.exists():
        video_files = list(video_dir.glob("shot_*.mp4"))
        print(f"✓ Video directory found: {video_dir}")
        print(f"  Found {len(video_files)} video files")
    else:
        print(f"✗ Video directory not found: {video_dir}")
        all_ok = False

    print()

    # Check config file
    config_file = Path("config.yaml")
    if config_file.exists():
        print(f"✓ Config file found: {config_file}")
        with open(config_file) as f:
            content = f.read()
            if "device: cpu" in content:
                print("  ✓ Configured for CPU")
            elif "device: cuda" in content:
                print("  ⚠️  Warning: Still configured for CUDA (should be CPU on Mac)")
    else:
        print(f"✗ Config file not found: {config_file}")
        all_ok = False

    print()

    # Summary
    if all_ok:
        print("=== ✓ All checks passed! ===")
        print("\nYou can proceed with:")
        print("  1. Extract frames: python3 extract_first_frames.py")
        print("  2. Run evaluation: ./run_evaluation.sh")
    else:
        print("=== ✗ Some checks failed ===")
        print("\nPlease install missing dependencies:")
        print("  pip install -r requirements.txt")

    print()

if __name__ == "__main__":
    main()
