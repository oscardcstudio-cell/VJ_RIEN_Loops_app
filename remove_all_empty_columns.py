#!/usr/bin/env python3
"""
Remove ALL truly empty columns from Resolume AVC file.
A column is considered empty if it has no clips at all, or only empty clip slots.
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
print("  Removing ALL Empty Columns from Resolume AVC")
print("=" * 60)
print()

# Backup AVC
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_path = AVC_FILE.with_suffix(f'.avc.backup_empty_{timestamp}')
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

        # Find all clips in this column across all layers
        clips_in_column = column.findall('.//Clip')

        # Check if column has any real content
        has_content = False

        for clip in clips_in_column:
            # Check if clip has a VideoFile
            video_files = list(clip.iter('VideoFile'))
            if video_files:
                for vf in video_files:
                    file_path = vf.get('value', '')
                    if file_path:  # Has a file path (even if file doesn't exist)
                        has_content = True
                        break

            # Check if it's a generator/source
            if not has_content:
                sources = list(clip.iter('Source'))
                if sources:
                    has_content = True

            # Check if it has audio
            if not has_content:
                audio_files = list(clip.iter('AudioFile'))
                if audio_files:
                    for af in audio_files:
                        file_path = af.get('value', '')
                        if file_path:
                            has_content = True
                            break

            if has_content:
                break

        # If column truly has no content, mark for removal
        if not has_content:
            columns_to_remove.append(column)
            print(f"  → Column {col_index}: Empty, will remove")

    # Remove empty columns
    for column in columns_to_remove:
        deck.remove(column)
        columns_removed += 1

# Update numColumns
if columns_removed > 0:
    current_cols = int(root.get('numColumns', 0))
    new_cols = max(0, current_cols - columns_removed)
    root.set('numColumns', str(new_cols))
    print(f"\n  Updated numColumns: {current_cols} → {new_cols}")

# Save
tree.write(AVC_FILE, encoding='utf-8', xml_declaration=True)
print(f"\n✓ Removed {columns_removed} empty columns")
print(f"✓ File saved: {AVC_FILE}")
print("\n" + "=" * 60)
print("Ferme et recharge le fichier dans Resolume!")
print("=" * 60)
