#!/usr/bin/env python3
"""
Script to organize ViMax output videos into ViStoryBench expected structure.
Copies videos from ViMax working directory to vistorybench outputs directory.
"""

import os
import shutil
from pathlib import Path

# Source directory (your generated videos)
source_dir = Path("/Users/livia/vscode-proj/NLP-Video_Agent-Project/ViMax-main-Camel/.working_dir/script2video_Camel/20251130_022715/shots")

# Target directory (vistorybench expects this structure)
target_base = Path("/Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench/data/outputs")
method_name = "vimax_camel"
mode_name = "nanobanana"
language = "en"
timestamp = "20251130_022715"
story_id = "03"  # Assuming this is story 01

# Create target directory structure (vistorybench expects: timestamp/story_id/shots/)
target_dir = target_base / method_name / mode_name / language / timestamp / story_id / "shots"
target_dir.mkdir(parents=True, exist_ok=True)

print(f"Source directory: {source_dir}")
print(f"Target directory: {target_dir}")
print()

# Copy video files
shot_dirs = sorted([d for d in source_dir.iterdir() if d.is_dir()], key=lambda x: int(x.name))
copied_count = 0

for shot_dir in shot_dirs:
    shot_num = int(shot_dir.name)
    video_file = shot_dir / "video.mp4"

    if video_file.exists():
        # Target filename: shot_XX.mp4
        target_filename = f"shot_{shot_num:02d}.mp4"
        target_path = target_dir / target_filename

        # Copy the file
        shutil.copy2(video_file, target_path)
        print(f"✓ Copied shot {shot_num:02d}: {video_file} -> {target_path}")
        copied_count += 1
    else:
        print(f"✗ Missing video.mp4 in shot {shot_num}: {shot_dir}")

print()
print(f"Summary: Copied {copied_count} video files")
print(f"Target structure: {target_dir}")
