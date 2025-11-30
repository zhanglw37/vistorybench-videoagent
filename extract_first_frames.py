#!/usr/bin/env python3
"""
Script to extract first frames from videos for vistorybench evaluation.
"""

import cv2
from pathlib import Path
import os

# Configuration
method_name = "vimax_camel"
mode_name = "nanobanana"
language = "en"
timestamp = "20251130_022715"
story_id = "03"

# Paths
base_dir = Path("/Users/livia/vscode-proj/NLP-Video_Agent-Project/vistorybench/data/outputs")
video_dir = base_dir / method_name / mode_name / language / timestamp / story_id / "shots"
output_dir = base_dir / method_name / mode_name / language / timestamp / story_id / "shots"

print(f"Extracting first frames from videos in: {video_dir}")
print(f"Saving to: {output_dir}")
print()

# Create output directory if needed
output_dir.mkdir(parents=True, exist_ok=True)

# Process all video files
video_files = sorted(video_dir.glob("shot_*.mp4"))
extracted_count = 0

for video_file in video_files:
    # Get shot number from filename
    shot_name = video_file.stem  # e.g., "shot_00"

    # Output image filename (replace .mp4 with .png)
    output_image = output_dir / f"{shot_name}.png"

    # If image already exists, skip
    if output_image.exists():
        print(f"⊙ Skipped {shot_name} (already exists)")
        continue

    # Open video and extract first frame
    cap = cv2.VideoCapture(str(video_file))
    ret, frame = cap.read()

    if ret:
        # Save frame as PNG
        cv2.imwrite(str(output_image), frame)
        print(f"✓ Extracted {shot_name}: {output_image}")
        extracted_count += 1
    else:
        print(f"✗ Failed to read {shot_name}: {video_file}")

    cap.release()

print()
print(f"Summary: Extracted {extracted_count} first frames")
print(f"Output directory: {output_dir}")
