#!/usr/bin/env python3
"""
Final AVC cleanup:
1. Find all clips referencing moved videos
2. Remove those clips
3. Remove columns that become empty
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import shutil
from datetime import datetime
import sys
import codecs

if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

AVC_FILE = Path(r"C:\Users\oscar\Documents\Resolume Arena\Compositions\NAME 10.24_03.avc")
MOVED_VIDEOS_DIR = Path(r"F:\VJ\_removed_videos")
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.avi', '.mkv', '.wmv', '.flv', '.webm'}

print("=" * 60)
print("  Final AVC Cleanup")
print("=" * 60)

# Step 1: Build set of all moved video filenames
print("\n[1/4] Scanning moved videos...")
moved_filenames = set()
for f in MOVED_VIDEOS_DIR.rglob('*'):
    if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS:
        moved_filenames.add(f.name.lower())

print(f"  Found {len(moved_filenames)} moved videos")

# Step 2: Backup
print("\n[2/4] Creating backup...")
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_final_{timestamp}')
shutil.copy2(AVC_FILE, backup_path)
print(f"  ✓ {backup_path.name}")

# Step 3: Parse XML and remove clips
print("\n[3/4] Removing clips referencing moved videos...")
tree = ET.parse(AVC_FILE)
root = tree.getroot()

clips_removed = 0
removed_columns = set()  # Track which columnIndex values lost clips

for parent in root.iter():
    clips_to_remove = []
    for clip in parent.findall('Clip'):
        for video_file in clip.iter('VideoFile'):
            file_path = video_file.get('value', '')
            if file_path:
                filename = Path(file_path).name.lower()
                if filename in moved_filenames:
                    clips_to_remove.append(clip)
                    col_idx = clip.get('columnIndex', '?')
                    removed_columns.add(col_idx)
                    break

    for clip in clips_to_remove:
        col_idx = clip.get('columnIndex', '?')
        # Get clip name for logging
        clip_name = "?"
        for p in clip.iter('Param'):
            if p.get('name') == 'Name':
                clip_name = p.get('value', '?')
                break
        parent.remove(clip)
        clips_removed += 1

print(f"  ✓ Removed {clips_removed} clips")

# Step 4: Remove empty columns
print("\n[4/4] Removing empty columns...")

# Build map of which columnIndex values still have content
columns_with_content = set()

for deck in root.findall('.//Deck'):
    for clip in deck.findall('.//Clip'):
        col_idx = clip.get('columnIndex')
        if col_idx is None:
            continue

        # Check if clip has real content
        has_content = False
        for vf in clip.iter('VideoFile'):
            if vf.get('value', ''):
                has_content = True
                break
        if not has_content:
            for src in clip.iter('Source'):
                has_content = True
                break
        if not has_content:
            for af in clip.iter('AudioFile'):
                if af.get('value', ''):
                    has_content = True
                    break

        if has_content:
            columns_with_content.add(col_idx)

# Now remove all clips in columns that have NO content at all
empty_columns = set()
columns_clips_removed = 0

for deck in root.findall('.//Deck'):
    clips_to_remove = []
    for clip in deck.findall('.//Clip'):
        col_idx = clip.get('columnIndex')
        if col_idx and col_idx not in columns_with_content:
            clips_to_remove.append(clip)
            empty_columns.add(col_idx)

    for clip in clips_to_remove:
        deck.remove(clip)
        columns_clips_removed += 1

print(f"  ✓ Removed {len(empty_columns)} empty columns ({columns_clips_removed} empty clip slots)")

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)

print("\n" + "=" * 60)
print(f"  DONE!")
print(f"  Clips removed: {clips_removed}")
print(f"  Empty columns removed: {len(empty_columns)}")
print(f"  Backup: {backup_path.name}")
print("=" * 60)
print("\nFerme et recharge le fichier dans Resolume!")
