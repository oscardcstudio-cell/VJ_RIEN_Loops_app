#!/usr/bin/env python3
"""
Quick script to clean up the AVC file after videos were moved.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import shutil
from datetime import datetime
import sys
import codecs

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

AVC_FILE = Path(r"C:\Users\oscar\Documents\Resolume Arena\Compositions\NAME 10.24_03.avc")
MOVED_VIDEOS_DIR = Path(r"F:\VJ\_removed_videos")

# Get list of moved videos
moved_videos = []
if MOVED_VIDEOS_DIR.exists():
    for video_file in MOVED_VIDEOS_DIR.rglob('*.mov'):
        moved_videos.append(video_file.name.lower())
    for video_file in MOVED_VIDEOS_DIR.rglob('*.mp4'):
        moved_videos.append(video_file.name.lower())

print(f"Found {len(moved_videos)} moved videos:")
for v in moved_videos:
    print(f"  - {v}")

if not moved_videos:
    print("No moved videos found!")
    exit(1)

# Backup AVC
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_cleanup_{timestamp}')
shutil.copy2(AVC_FILE, backup_path)
print(f"\n✓ Backup created: {backup_path}")

# Parse XML
tree = ET.parse(AVC_FILE)
root = tree.getroot()

clips_removed = 0

# Find and remove clips
for parent in root.iter():
    clips_to_remove = []
    for clip in parent.findall('Clip'):
        for video_file in clip.iter('VideoFile'):
            file_path = video_file.get('value', '')
            filename_in_avc = Path(file_path).name.lower()

            # Check if this video is in our moved list (exact match or partial match)
            should_remove = False
            for moved_video in moved_videos:
                # Exact match
                if filename_in_avc == moved_video:
                    should_remove = True
                    break
                # Or check if the moved video contains the avc filename (e.g., "suicide" in "sac suicide.mov")
                if moved_video in filename_in_avc or filename_in_avc in moved_video:
                    should_remove = True
                    break

            if should_remove:
                clips_to_remove.append(clip)
                print(f"  → Will remove clip: {Path(file_path).name}")
                break

    for clip in clips_to_remove:
        parent.remove(clip)
        clips_removed += 1

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)
print(f"\n✓ Removed {clips_removed} clips from {AVC_FILE.name}")
print(f"✓ File saved: {AVC_FILE}")
