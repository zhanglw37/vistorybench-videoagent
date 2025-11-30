#!/usr/bin/env python3
"""
Script to extract first frames from videos using ffmpeg.
"""

import subprocess
from pathlib import Path
import os

# Configuration
method_name = "vimax_camel"
mode_name = "nanobanana"
language = "en"
timestamp = "20251130_022715"
story_id = "01"

# Paths
base_dir = Path("/Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench/data/outputs")
video_dir = base_dir / method_name / mode_name / language / timestamp / "shots" / story_id
output_dir = base_dir / method_name / mode_name / language / timestamp / "shots" / story_id

print(f"Extracting first frames from videos in: {video_dir}")
print(f"Saving to: {output_dir}")
print()

# Create output directory if needed
output_dir.mkdir(parents=True, exist_ok=True)

# Process all video files
video_files = sorted(video_dir.glob("shot_*.mp4"))
extracted_count = 0
skipped_count = 0

for video_file in video_files:
    # Get shot number from filename
    shot_name = video_file.stem  # e.g., "shot_00"

    # Output image filename (replace .mp4 with .png)
    output_image = output_dir / f"{shot_name}.png"

    # If image already exists, skip
    if output_image.exists():
        print(f"⊙ Skipped {shot_name} (already exists)")
        skipped_count += 1
        continue

    # Use ffmpeg to extract first frame
    cmd = [
        'ffmpeg',
        '-i', str(video_file),
        '-vframes', '1',
        '-f', 'image2',
        '-y',  # Overwrite output file
        str(output_image)
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✓ Extracted {shot_name}: {output_image}")
        extracted_count += 1
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to extract {shot_name}: {e}")
    except FileNotFoundError:
        print(f"✗ ffmpeg not found. Please install ffmpeg first.")
        print(f"  On Mac: brew install ffmpeg")
        break

print()
print(f"Summary: Extracted {extracted_count} first frames, Skipped {skipped_count}")
print(f"Output directory: {output_dir}")
