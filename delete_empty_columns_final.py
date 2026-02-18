#!/usr/bin/env python3
"""
Delete empty columns by removing all clips with the same columnIndex
if ALL clips in that columnIndex across all layers are empty.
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

print("=" * 60)
print("  Deleting Empty Columns (by columnIndex)")
print("=" * 60)
print()

# Backup AVC
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_final_{timestamp}')
shutil.copy2(AVC_FILE, backup_path)
print(f"✓ Backup created: {backup_path.name}\n")

# Parse XML
tree = ET.parse(AVC_FILE)
root = tree.getroot()

# Step 1: Analyze all clips and group by columnIndex
column_analysis = {}  # {columnIndex: {'has_content': bool, 'clips': [clip_elements]}}

for deck in root.findall('.//Deck'):
    for clip in deck.findall('.//Clip'):
        col_idx = clip.get('columnIndex')

        if col_idx is None:
            continue

        if col_idx not in column_analysis:
            column_analysis[col_idx] = {'has_content': False, 'clips': []}

        column_analysis[col_idx]['clips'].append(clip)

        # Check if this clip has content
        has_content = False

        # Check for VideoFile
        for video_file in clip.iter('VideoFile'):
            file_path = video_file.get('value', '')
            if file_path:
                has_content = True
                break

        # Check for Source (generators)
        if not has_content:
            for source in clip.iter('Source'):
                has_content = True
                break

        # Check for AudioFile
        if not has_content:
            for audio_file in clip.iter('AudioFile'):
                file_path = audio_file.get('value', '')
                if file_path:
                    has_content = True
                    break

        if has_content:
            column_analysis[col_idx]['has_content'] = True

# Step 2: Identify empty columns
empty_columns = []
for col_idx, data in column_analysis.items():
    if not data['has_content']:
        empty_columns.append(col_idx)
        print(f"  → Column {col_idx}: Empty (has {len(data['clips'])} empty clips)")

print(f"\nFound {len(empty_columns)} empty columns to delete\n")

if not empty_columns:
    print("No empty columns found!")
    sys.exit(0)

# Step 3: Remove all clips in empty columns
clips_removed = 0

for deck in root.findall('.//Deck'):
    clips_to_remove = []

    for clip in deck.findall('.//Clip'):
        col_idx = clip.get('columnIndex')
        if col_idx in empty_columns:
            clips_to_remove.append(clip)

    for clip in clips_to_remove:
        deck.remove(clip)
        clips_removed += 1

# Step 4: Update numColumns
current_cols = int(root.get('numColumns', 0))
new_cols = max(0, current_cols - len(empty_columns))
root.set('numColumns', str(new_cols))

print(f"Updated numColumns: {current_cols} → {new_cols}")
print(f"Removed {clips_removed} clips from {len(empty_columns)} empty columns")

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)
print(f"\n✓ File saved: {AVC_FILE}")
print("\n" + "=" * 60)
print("FERME Resolume et RECHARGE le fichier!")
print("=" * 60)
