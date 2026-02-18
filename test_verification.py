#!/usr/bin/env python3
"""
Quick test to verify path finding for your video list.
This will check if all files in your list can be found.
"""

from pathlib import Path
import sys

# Configuration
VIDEO_SOURCE = Path(r"F:\VJ\videos converties classées par genre")
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.avi', '.mkv', '.wmv', '.flv', '.webm'}


def find_video(filename, source_dir):
    """
    Find a video file in the source directory.

    Args:
        filename: Name of file to find
        source_dir: Directory to search in

    Returns:
        Path object if found, None otherwise
    """
    # Try direct recursive search
    matches = list(source_dir.rglob(filename))

    if matches:
        return matches[0]

    # Try case-insensitive search on Windows
    if sys.platform == 'win32':
        for file in source_dir.rglob('*'):
            if file.is_file() and file.name.lower() == filename.lower():
                return file

    return None


def test_file_list(list_file):
    """
    Test if all files in the list can be found.

    Args:
        list_file: Path to text file with video filenames
    """
    # Set UTF-8 encoding for Windows console
    if sys.platform == 'win32':
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

    print("=" * 60)
    print("  🔍 Test de Vérification des Fichiers")
    print("=" * 60)
    print()

    if not VIDEO_SOURCE.exists():
        print(f"❌ Erreur: Dossier source non trouvé!")
        print(f"   {VIDEO_SOURCE}")
        return

    print(f"📁 Source: {VIDEO_SOURCE}")
    print()

    # Read file list
    try:
        with open(list_file, 'r', encoding='utf-8') as f:
            filenames = [line.strip() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"❌ Fichier non trouvé: {list_file}")
        return
    except Exception as e:
        print(f"❌ Erreur de lecture: {e}")
        return

    if not filenames:
        print("❌ Le fichier est vide!")
        return

    print(f"📋 Liste: {list_file}")
    print(f"   {len(filenames)} fichiers à vérifier")
    print()
    print("Recherche en cours...")
    print()

    found = {}
    not_found = []

    for filename in filenames:
        path = find_video(filename, VIDEO_SOURCE)
        if path:
            found[filename] = path
        else:
            not_found.append(filename)

    # Display results
    print("=" * 60)
    print("  📊 Résultats")
    print("=" * 60)
    print()

    if found:
        print(f"✅ TROUVÉS ({len(found)}/{len(filenames)}):")
        print()
        for filename, path in found.items():
            try:
                rel_path = path.relative_to(VIDEO_SOURCE)
                print(f"  ✓ {filename}")
                print(f"    └─ {rel_path}")
                print()
            except ValueError:
                print(f"  ✓ {filename}")
                print(f"    └─ {path}")
                print()

    if not_found:
        print(f"❌ NON TROUVÉS ({len(not_found)}/{len(filenames)}):")
        print()
        for filename in not_found:
            print(f"  ✗ {filename}")
        print()
        print("💡 Suggestions:")
        print("   - Vérifie l'orthographe des noms")
        print("   - Utilise le dashboard pour trouver les vrais noms")
        print("   - Lance: start_dashboard.bat")

    print("=" * 60)

    # Summary
    if not_found:
        print()
        print(f"⚠️  {len(not_found)} fichier(s) manquant(s)")
        print("   Utilise le dashboard pour les trouver!")
    else:
        print()
        print("🎉 Tous les fichiers sont trouvés!")
        print("   Tu peux lancer le cleanup!")

    print("=" * 60)


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python test_verification.py <fichier.txt>")
        print()
        print("Exemple:")
        print('  python test_verification.py "liste des loops à enlever.txt"')
        return

    list_file = sys.argv[1]
    test_file_list(list_file)


if __name__ == "__main__":
    main()
