#!/usr/bin/env python3
"""
Remove columns from AVC that reference moved videos.
Only removes columns where ALL clips reference moved videos.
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

print("=" * 60)
print("  Removing Columns with Moved Videos")
print("=" * 60)
print()

# Get list of moved videos
moved_videos = []
if MOVED_VIDEOS_DIR.exists():
    for video_file in MOVED_VIDEOS_DIR.rglob('*.mov'):
        moved_videos.append(video_file.name.lower())
    for video_file in MOVED_VIDEOS_DIR.rglob('*.mp4'):
        moved_videos.append(video_file.name.lower())

print(f"Moved videos to check: {len(moved_videos)}")
for v in moved_videos:
    print(f"  - {v}")
print()

if not moved_videos:
    print("No moved videos found!")
    sys.exit(1)

# Backup AVC
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_remove_cols_{timestamp}')
shutil.copy2(AVC_FILE, backup_path)
print(f"✓ Backup created: {backup_path.name}\n")

# Parse XML
tree = ET.parse(AVC_FILE)
root = tree.getroot()

columns_removed = 0

# Find all Decks
for deck in root.findall('.//Deck'):
    columns_to_remove = []

    # Check each Column
    for column in deck.findall('Column'):
        col_index = column.get('columnIndex', '?')

        # Find all clips in this column
        clips = column.findall('.//Clip')

        if not clips:
            # Empty column, skip
            continue

        # Check if ANY clip in this column references a moved video
        has_moved_video = False

        for clip in clips:
            for video_file in clip.iter('VideoFile'):
                file_path = video_file.get('value', '')
                if file_path:
                    filename_in_avc = Path(file_path).name.lower()

                    # Check if this matches any moved video
                    for moved_video in moved_videos:
                        if (filename_in_avc == moved_video or
                            moved_video in filename_in_avc or
                            filename_in_avc in moved_video):
                            has_moved_video = True
                            print(f"  → Column {col_index}: Found moved video '{filename_in_avc}'")
                            break

                    if has_moved_video:
                        break

            if has_moved_video:
                break

        # If this column has a moved video, mark for removal
        if has_moved_video:
            columns_to_remove.append(column)

    # Remove marked columns
    for column in columns_to_remove:
        col_index = column.get('columnIndex', '?')
        deck.remove(column)
        columns_removed += 1
        print(f"  ✓ Removed column {col_index}")

# Update numColumns
if columns_removed > 0:
    current_cols = int(root.get('numColumns', 0))
    new_cols = max(0, current_cols - columns_removed)
    root.set('numColumns', str(new_cols))
    print(f"\n  Updated numColumns: {current_cols} → {new_cols}")

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)
print(f"\n✓ Removed {columns_removed} columns with moved videos")
print(f"✓ File saved: {AVC_FILE}")
print("\n" + "=" * 60)
print("Recharge le fichier dans Resolume!")
print("=" * 60)
