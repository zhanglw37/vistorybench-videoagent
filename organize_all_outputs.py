#!/usr/bin/env python3
"""
Automatically organize all ViMax batch outputs to ViStoryBench structure.

This script:
1. Scans ViMax .working_dir/{story_id}/{timestamp}/ for all completed stories
2. Copies videos to vistorybench structure
3. Extracts first frames as PNG
4. Supports batch processing

Usage:
    # Organize all stories from a specific timestamp
    python organize_all_outputs.py --timestamp 20251130_022715

    # Organize specific stories
    python organize_all_outputs.py --timestamp 20251130_022715 --stories 01 03

    # Force overwrite existing files
    python organize_all_outputs.py --timestamp 20251130_022715 --force
"""

import argparse
import json
import shutil
import cv2
from pathlib import Path
from typing import Optional


# ============================================================================
# CONFIGURATION
# ============================================================================

VIMAX_ROOT = Path(__file__).parent.parent / "ViMax-main-Camel"
VISTORYBENCH_ROOT = Path(__file__).parent
VIMAX_WORKING_DIR = VIMAX_ROOT / ".working_dir"
VISTORYBENCH_OUTPUTS = VISTORYBENCH_ROOT / "data" / "outputs"

METHOD_NAME = "vimax_camel"
MODE_NAME = "nanobanana"


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def extract_first_frame(video_path: Path, output_path: Path) -> bool:
    """Extract first frame from video as PNG"""
    try:
        cap = cv2.VideoCapture(str(video_path))
        ret, frame = cap.read()
        cap.release()

        if ret:
            cv2.imwrite(str(output_path), frame)
            return True
        else:
            return False
    except Exception as e:
        print(f"    ⚠️  Error extracting frame: {e}")
        return False


def find_completed_stories(timestamp: str) -> list[tuple[str, Path]]:
    """
    Find all completed stories for a given timestamp.

    Returns:
        List of (story_id, working_dir_path) tuples
    """
    if not VIMAX_WORKING_DIR.exists():
        return []

    completed = []

    for story_dir in VIMAX_WORKING_DIR.iterdir():
        if not story_dir.is_dir() or not story_dir.name.isdigit():
            continue

        story_id = story_dir.name
        timestamp_dir = story_dir / timestamp

        if not timestamp_dir.exists():
            continue

        # Check if completed
        final_video = timestamp_dir / "final_video.mp4"
        completed_marker = timestamp_dir / ".completed"
        shots_dir = timestamp_dir / "shots"

        if final_video.exists() or completed_marker.exists() or shots_dir.exists():
            completed.append((story_id, timestamp_dir))

    return sorted(completed, key=lambda x: x[0])


def get_story_language(story_id: str) -> str:
    """Get language from story.json"""
    dataset_root = VIMAX_ROOT / "ViStoryBench_data" / "ViStoryBench"
    story_json = dataset_root / story_id / "story.json"

    if not story_json.exists():
        return "en"  # Default to English

    try:
        with open(story_json, encoding="utf-8") as f:
            story_data = json.load(f)
            return story_data.get("language", "en")
    except Exception:
        return "en"


def organize_story(
    story_id: str,
    working_dir: Path,
    timestamp: str,
    language: str,
    force: bool = False
) -> Optional[int]:
    """
    Organize a single story to ViStoryBench structure.

    Returns:
        Number of shots organized, or None if failed
    """
    print(f"\n{'─'*80}")
    print(f"📦 Story {story_id} ({language})")
    print(f"{'─'*80}")

    # Target directory
    target_dir = (
        VISTORYBENCH_OUTPUTS /
        METHOD_NAME /
        MODE_NAME /
        language /
        timestamp /
        story_id /
        "shots"
    )

    if target_dir.exists() and not force:
        print(f"  ⚠️  Already exists (use --force to overwrite)")
        # Count existing files
        existing_count = len(list(target_dir.glob("shot_*.mp4")))
        return existing_count

    target_dir.mkdir(parents=True, exist_ok=True)

    # Find shots
    shots_dir = working_dir / "shots"
    if not shots_dir.exists():
        print(f"  ❌ Shots directory not found: {shots_dir}")
        return None

    # Copy and process
    shot_dirs = sorted(
        [d for d in shots_dir.iterdir() if d.is_dir()],
        key=lambda x: int(x.name) if x.name.isdigit() else 0
    )

    copied_count = 0
    frame_count = 0

    for shot_dir in shot_dirs:
        try:
            shot_num = int(shot_dir.name)
        except ValueError:
            continue

        video_file = shot_dir / "video.mp4"
        if not video_file.exists():
            print(f"  ⚠️  Missing shot {shot_num:02d}")
            continue

        # Copy video
        target_video = target_dir / f"shot_{shot_num:02d}.mp4"
        shutil.copy2(video_file, target_video)
        copied_count += 1

        # Extract frame
        target_png = target_dir / f"shot_{shot_num:02d}.png"
        if extract_first_frame(video_file, target_png):
            frame_count += 1

        print(f"  ✓ Shot {shot_num:02d}")

    print(f"  ✅ {copied_count} videos, {frame_count} frames")
    return copied_count


# ============================================================================
# MAIN FUNCTION
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Organize ViMax batch outputs for ViStoryBench evaluation"
    )
    parser.add_argument(
        "--timestamp",
        required=True,
        help="Timestamp to organize (e.g., 20251130_022715)"
    )
    parser.add_argument(
        "--stories",
        nargs="+",
        help="Only organize specific stories (e.g., 01 03 05)"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing files"
    )
    parser.add_argument(
        "--vimax-root",
        type=Path,
        default=VIMAX_ROOT,
        help=f"ViMax root directory (default: {VIMAX_ROOT})"
    )

    args = parser.parse_args()

    print(f"\n{'='*80}")
    print(f"📦 Organize ViMax Outputs → ViStoryBench")
    print(f"{'='*80}")
    print(f"Timestamp: {args.timestamp}")
    print(f"ViMax: {args.vimax_root}")
    print(f"ViStoryBench: {VISTORYBENCH_ROOT}")
    print(f"{'='*80}\n")

    # Find completed stories
    completed_stories = find_completed_stories(args.timestamp)

    if not completed_stories:
        print(f"❌ No completed stories found for timestamp: {args.timestamp}")
        print(f"\n💡 Check: {VIMAX_WORKING_DIR}")
        return

    # Filter if specific stories requested
    if args.stories:
        requested = {s.zfill(2) for s in args.stories}
        completed_stories = [
            (sid, wdir) for sid, wdir in completed_stories
            if sid in requested
        ]

        if not completed_stories:
            print(f"❌ None of the requested stories found")
            return

    print(f"Found {len(completed_stories)} story(ies) to organize:\n")
    for story_id, _ in completed_stories:
        lang = get_story_language(story_id)
        print(f"  • Story {story_id} ({lang})")

    # Organize each story
    print(f"\n{'='*80}")
    print(f"Starting organization...")
    print(f"{'='*80}")

    results = {}
    for story_id, working_dir in completed_stories:
        language = get_story_language(story_id)
        shot_count = organize_story(
            story_id=story_id,
            working_dir=working_dir,
            timestamp=args.timestamp,
            language=language,
            force=args.force
        )
        results[story_id] = shot_count

    # Summary
    print(f"\n{'='*80}")
    print(f"📊 Summary")
    print(f"{'='*80}")

    successful = sum(1 for v in results.values() if v is not None and v > 0)
    total_shots = sum(v for v in results.values() if v is not None)

    print(f"✅ Organized: {successful}/{len(completed_stories)} stories")
    print(f"📹 Total shots: {total_shots}")

    if successful > 0:
        # Group by language for eval commands
        languages = {}
        for story_id in results.keys():
            lang = get_story_language(story_id)
            if lang not in languages:
                languages[lang] = []
            languages[lang].append(story_id)

        print(f"\n🔬 Run evaluation with:")
        for lang, stories in languages.items():
            print(f"\n  # Language: {lang} ({len(stories)} stories)")
            print(f"  python bench_run.py \\")
            print(f"    --method {METHOD_NAME} \\")
            print(f"    --mode {MODE_NAME} \\")
            print(f"    --language {lang} \\")
            print(f"    --timestamp {args.timestamp} \\")
            print(f"    --metrics aesthetic diversity csd cids")

        print(f"\n📁 Outputs at:")
        print(f"   {VISTORYBENCH_OUTPUTS / METHOD_NAME / MODE_NAME}")

    print(f"\n{'='*80}\n")


if __name__ == "__main__":
    main()
