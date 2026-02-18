#!/usr/bin/env python3
"""
Remove empty columns from Resolume AVC file after clips were deleted.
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
print("  Removing Empty Columns from Resolume AVC")
print("=" * 60)
print()

# Backup AVC
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_empty_cols_{timestamp}')
shutil.copy2(AVC_FILE, backup_path)
print(f"✓ Backup created: {backup_path.name}\n")

# Parse XML
tree = ET.parse(AVC_FILE)
root = tree.getroot()

# Find all Decks
columns_removed = 0
for deck in root.findall('.//Deck'):
    columns_to_remove = []

    # Check each Column in this Deck
    for column in deck.findall('Column'):
        # Check if this column has any clips with valid video files
        has_valid_clips = False

        for clip in column.findall('.//Clip'):
            # Check if clip has a VideoFile that exists
            video_files = list(clip.iter('VideoFile'))
            if video_files:
                for vf in video_files:
                    file_path = vf.get('value', '')
                    if file_path and Path(file_path).exists():
                        has_valid_clips = True
                        break

            # Also check if it's a generator/source clip (no file needed)
            sources = list(clip.iter('Source'))
            if sources:
                has_valid_clips = True
                break

            if has_valid_clips:
                break

        # If column has no valid clips, mark for removal
        if not has_valid_clips:
            col_index = column.get('columnIndex', '?')
            columns_to_remove.append(column)
            print(f"  → Will remove empty column {col_index}")

    # Remove empty columns
    for column in columns_to_remove:
        deck.remove(column)
        columns_removed += 1

# Update numColumns attribute
if columns_removed > 0:
    current_cols = int(root.get('numColumns', 0))
    new_cols = current_cols - columns_removed
    root.set('numColumns', str(new_cols))
    print(f"\n  Updated numColumns: {current_cols} → {new_cols}")

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)
print(f"\n✓ Removed {columns_removed} empty columns")
print(f"✓ File saved: {AVC_FILE}")
print("\n" + "=" * 60)
print("Recharge le fichier dans Resolume pour voir les changements!")
print("=" * 60)
