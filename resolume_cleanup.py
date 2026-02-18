#!/usr/bin/env python3
"""
Resolume Video Cleanup Tool

This tool helps manage Resolume Arena 6 projects by:
1. Moving specified video files to a separate folder
2. Removing corresponding clip entries from .avc composition files

Author: Claude
Date: 2026-02-15
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import shutil
import logging
from datetime import datetime
import sys
import os


# Configuration
DEFAULT_VIDEO_SOURCE = r"F:\VJ\videos converties classées par genre"
DEFAULT_DESTINATION = r"F:\VJ\_removed_videos"  # Now preserves folder structure!
COMPOSITIONS_DIR = r"C:\Users\oscar\Documents\Resolume Arena\Compositions"
DEFAULT_AVC_FILE = "NAME 10.24_03.avc"


class ResolumeCleanup:
    """Main class for handling Resolume video cleanup operations."""

    def __init__(self):
        self.logger = self.setup_logging()
        self.video_source = Path(DEFAULT_VIDEO_SOURCE)
        self.destination = Path(DEFAULT_DESTINATION)
        self.compositions_dir = Path(COMPOSITIONS_DIR)

    def setup_logging(self):
        """Configure logging to file and console."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_filename = f"resolume_cleanup_{timestamp}.log"

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_filename, encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        return logging.getLogger(__name__)

    def read_file_list(self, filepath):
        """
        Read list of video filenames from text file.

        Args:
            filepath: Path to text file containing filenames (one per line)

        Returns:
            List of filenames (stripped of whitespace)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                filenames = [line.strip() for line in f if line.strip()]
            self.logger.info(f"Read {len(filenames)} filenames from {filepath}")
            return filenames
        except FileNotFoundError:
            self.logger.error(f"File not found: {filepath}")
            return None
        except Exception as e:
            self.logger.error(f"Error reading file list: {e}")
            return None

    def find_videos(self, filenames):
        """
        Search for video files recursively in the source directory.

        Args:
            filenames: List of filenames to search for

        Returns:
            Dict mapping filename to full Path object
        """
        found = {}
        not_found = []

        print(f"\nSearching for videos in {self.video_source}...")
        self.logger.info(f"Searching for {len(filenames)} videos in {self.video_source}")

        for filename in filenames:
            # Search recursively with case-insensitive matching
            matches = list(self.video_source.rglob(filename))

            # Try case-insensitive search on Windows
            if not matches and sys.platform == 'win32':
                for file in self.video_source.rglob('*'):
                    if file.is_file() and file.name.lower() == filename.lower():
                        matches.append(file)
                        break

            if matches:
                found[filename] = matches[0]
                print(f"✓ Found: {matches[0]}")
                self.logger.info(f"Found: {filename} -> {matches[0]}")
            else:
                not_found.append(filename)
                print(f"✗ Not found: {filename}")
                self.logger.warning(f"Not found: {filename}")

        return found, not_found

    def list_avc_files(self):
        """
        List all .avc files in the Compositions directory.

        Returns:
            Sorted list of .avc file paths
        """
        if not self.compositions_dir.exists():
            self.logger.error(f"Compositions directory not found: {self.compositions_dir}")
            return []

        avc_files = sorted(self.compositions_dir.glob("*.avc"))
        return avc_files

    def analyze_avc(self, avc_path, video_paths):
        """
        Analyze .avc file to find clips referencing the specified videos.

        Args:
            avc_path: Path to .avc file
            video_paths: Set of video file paths to search for

        Returns:
            List of clip elements to remove
        """
        try:
            tree = ET.parse(avc_path)
            root = tree.getroot()

            clips_to_remove = []

            # Convert video paths to strings for comparison (case-insensitive on Windows)
            video_paths_str = {str(p).lower() if sys.platform == 'win32' else str(p)
                              for p in video_paths}

            # Find all Clip elements
            for clip in root.iter('Clip'):
                # Look for VideoFile elements within this clip
                for video_file in clip.iter('VideoFile'):
                    file_path = video_file.get('value', '')
                    file_path_compare = file_path.lower() if sys.platform == 'win32' else file_path

                    if file_path_compare in video_paths_str:
                        clips_to_remove.append(clip)
                        self.logger.info(f"Found clip to remove: {file_path}")
                        break

            return clips_to_remove
        except ET.ParseError as e:
            self.logger.error(f"XML parse error in {avc_path}: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error analyzing AVC file: {e}")
            return None

    def backup_avc(self, avc_path):
        """
        Create a timestamped backup of the .avc file.

        Args:
            avc_path: Path to .avc file

        Returns:
            Path to backup file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = avc_path.with_suffix(f'.avc.backup_{timestamp}')

        try:
            shutil.copy2(avc_path, backup_path)
            self.logger.info(f"Created backup: {backup_path}")
            return backup_path
        except Exception as e:
            self.logger.error(f"Error creating backup: {e}")
            return None

    def remove_clips_from_avc(self, avc_path, video_paths):
        """
        Remove clips from .avc file that reference the specified videos.

        Args:
            avc_path: Path to .avc file
            video_paths: Set of video file paths to remove

        Returns:
            Number of clips removed
        """
        try:
            # Parse XML
            tree = ET.parse(avc_path)
            root = tree.getroot()

            # Convert video paths to strings for comparison
            video_paths_str = {str(p).lower() if sys.platform == 'win32' else str(p)
                              for p in video_paths}

            clips_removed = 0

            # We need to find the parent of the Clip element to remove it
            # Iterate through all elements that might contain Clip children
            for parent in root.iter():
                clips_to_remove = []
                for clip in parent.findall('Clip'):
                    # Check if this clip references any of our videos
                    for video_file in clip.iter('VideoFile'):
                        file_path = video_file.get('value', '')
                        file_path_compare = file_path.lower() if sys.platform == 'win32' else file_path

                        if file_path_compare in video_paths_str:
                            clips_to_remove.append(clip)
                            break

                # Remove clips from parent
                for clip in clips_to_remove:
                    parent.remove(clip)
                    clips_removed += 1

                    # Try to get position info for logging
                    layer = clip.get('layerIndex', '?')
                    column = clip.get('columnIndex', '?')
                    print(f"  Removed clip at Layer {layer}, Column {column}")
                    self.logger.info(f"Removed clip at Layer {layer}, Column {column}")

            # Save modified XML
            tree.write(avc_path, encoding='utf-8', xml_declaration=True)
            self.logger.info(f"Saved modified AVC file: {avc_path}")

            return clips_removed
        except Exception as e:
            self.logger.error(f"Error removing clips from AVC: {e}")
            return 0

    def move_videos(self, video_dict):
        """
        Move video files to destination folder, preserving folder structure.

        Args:
            video_dict: Dict mapping filename to Path object

        Returns:
            Number of files successfully moved
        """
        # Create destination folder if it doesn't exist
        self.destination.mkdir(parents=True, exist_ok=True)

        moved_count = 0

        for filename, source_path in video_dict.items():
            # Get relative path from video source to preserve structure
            try:
                rel_path = source_path.relative_to(self.video_source)
            except ValueError:
                # If file is not under video_source, use just the filename
                rel_path = Path(source_path.name)

            # Create destination path preserving directory structure
            dest_path = self.destination / rel_path

            # Create parent directories if they don't exist
            dest_path.parent.mkdir(parents=True, exist_ok=True)

            # Handle naming conflicts
            if dest_path.exists():
                counter = 1
                stem = dest_path.stem
                suffix = dest_path.suffix
                while dest_path.exists():
                    dest_path = dest_path.parent / f"{stem}_{counter}{suffix}"
                    counter += 1
                print(f"  Warning: File exists, renamed to {dest_path.name}")
                self.logger.warning(f"File exists, renamed to {dest_path.name}")

            try:
                shutil.move(str(source_path), str(dest_path))
                print(f"  {filename} → {rel_path}")
                self.logger.info(f"Moved: {source_path} → {dest_path}")
                moved_count += 1
            except Exception as e:
                print(f"  Error moving {filename}: {e}")
                self.logger.error(f"Error moving {filename}: {e}")

        return moved_count

    def run_interactive(self):
        """Run the interactive console menu."""
        print("=" * 50)
        print("    Resolume Video Cleanup Tool")
        print("=" * 50)
        print()

        # Step 1: Get input file
        while True:
            file_list_path = input("Enter path to text file with video filenames: ").strip()
            if not file_list_path:
                print("Error: Please provide a file path.")
                continue

            filenames = self.read_file_list(file_list_path)
            if filenames is not None:
                print(f"Found {len(filenames)} filenames in {file_list_path}")
                break
            else:
                print("Error: Could not read file. Please try again.")

        if not filenames:
            print("Error: File list is empty.")
            return

        # Step 2: Select .avc file
        avc_files = self.list_avc_files()
        if not avc_files:
            print(f"Error: No .avc files found in {self.compositions_dir}")
            return

        print("\nAvailable .avc files:")
        default_idx = None
        for i, avc in enumerate(avc_files, 1):
            if avc.name == DEFAULT_AVC_FILE:
                print(f"{i}. {avc.name} (DEFAULT)")
                default_idx = i - 1
            else:
                print(f"{i}. {avc.name}")

        while True:
            try:
                if default_idx is not None:
                    selection = input(f"\nSelect .avc file [Enter for default: {DEFAULT_AVC_FILE}]: ").strip()
                    if not selection:
                        idx = default_idx
                    else:
                        idx = int(selection) - 1
                else:
                    selection = input("\nSelect .avc file (enter number): ").strip()
                    idx = int(selection) - 1

                if 0 <= idx < len(avc_files):
                    selected_avc = avc_files[idx]
                    print(f"Selected: {selected_avc.name}")
                    break
                else:
                    print("Error: Invalid selection. Please try again.")
            except ValueError:
                print("Error: Please enter a number.")

        # Step 3: Confirm destination
        dest_input = input(f"\nDestination folder [{self.destination}]: ").strip()
        if dest_input:
            self.destination = Path(dest_input)
        print(f"Destination: {self.destination}")

        # Step 4: Search for videos
        found_videos, not_found = self.find_videos(filenames)

        if not found_videos:
            print("\nError: No videos found. Exiting.")
            return

        # Step 4.5: Verification of paths
        print("\n" + "=" * 50)
        print("📋 Vérification des fichiers:")
        print("=" * 50)

        print(f"\n✅ Trouvés ({len(found_videos)}/{len(filenames)}):")
        for filename, path in found_videos.items():
            # Show relative path for clarity
            try:
                rel_path = path.relative_to(self.video_source)
                print(f"  ✓ {filename}")
                print(f"    └─ {rel_path}")
            except ValueError:
                print(f"  ✓ {filename}")
                print(f"    └─ {path}")

        if not_found:
            print(f"\n❌ Non trouvés ({len(not_found)}):")
            for filename in not_found:
                print(f"  ✗ {filename}")

            print("\n⚠️  Attention: Certains fichiers n'ont pas été trouvés!")
            continue_anyway = input("Continuer quand même? (yes/no): ").strip().lower()
            if continue_anyway not in ['yes', 'y']:
                print("Opération annulée.")
                return

        print("\n" + "=" * 50)

        # Step 5: Analyze .avc file
        print(f"\nAnalyzing {selected_avc.name}...")
        video_paths = set(found_videos.values())
        clips_to_remove = self.analyze_avc(selected_avc, video_paths)

        if clips_to_remove is None:
            print("Error: Could not analyze .avc file.")
            return

        print(f"Found {len(clips_to_remove)} clips referencing these videos.")

        # Step 6: Preview and confirm
        print("\n" + "=" * 50)
        print("Summary:")
        print(f"- Files to move: {len(found_videos)}/{len(filenames)} ({len(not_found)} not found)")
        print(f"- Clips to remove: {len(clips_to_remove)}")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"- Backup will be created: {selected_avc.stem}.avc.backup_{timestamp}")
        print("=" * 50)

        confirm = input("\nProceed with cleanup? (yes/no): ").strip().lower()
        if confirm not in ['yes', 'y']:
            print("Cleanup cancelled.")
            return

        # Step 7: Execute
        print("\nCreating backup...")
        backup_path = self.backup_avc(selected_avc)
        if not backup_path:
            print("Error: Could not create backup. Aborting.")
            return

        print("Moving files...")
        moved_count = self.move_videos(found_videos)

        print(f"Updating {selected_avc.name}...")
        clips_removed = self.remove_clips_from_avc(selected_avc, video_paths)

        print("Saving modified composition...")

        # Step 8: Final report
        print("\n" + "=" * 50)
        print("✓ Cleanup complete!")
        print(f"Files moved: {moved_count}")
        print(f"Clips removed: {clips_removed}")
        print(f"Backup created at: {backup_path}")

        # Get log filename
        for handler in self.logger.handlers:
            if isinstance(handler, logging.FileHandler):
                print(f"Log saved: {handler.baseFilename}")
        print("=" * 50)


def main():
    """Main entry point."""
    cleanup = ResolumeCleanup()

    try:
        cleanup.run_interactive()
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\nUnexpected error: {e}")
        cleanup.logger.exception("Unexpected error occurred")
        sys.exit(1)


if __name__ == "__main__":
    main()
