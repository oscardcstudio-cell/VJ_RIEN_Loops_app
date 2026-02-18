#!/usr/bin/env python3
"""
Test script to verify the Resolume Video Cleanup system is working.
"""

from pathlib import Path
import sys


def test_paths():
    """Test that all required paths exist."""
    print("🔍 Testing paths...")

    paths = {
        "Video Source": Path(r"F:\VJ\videos converties classées par genre"),
        "Compositions": Path(r"C:\Users\oscar\Documents\VJ\Resolume Arena 6\Compositions"),
        "Current Directory": Path.cwd()
    }

    all_good = True
    for name, path in paths.items():
        if path.exists():
            print(f"  ✅ {name}: {path}")
        else:
            print(f"  ❌ {name}: {path} (NOT FOUND)")
            all_good = False

    return all_good


def test_files():
    """Test that all required script files exist."""
    print("\n📄 Testing script files...")

    required_files = [
        "dashboard_server.py",
        "video_finder_dashboard.html",
        "resolume_cleanup.py",
        "start_dashboard.bat"
    ]

    all_good = True
    for filename in required_files:
        path = Path(filename)
        if path.exists():
            size = path.stat().st_size
            print(f"  ✅ {filename} ({size:,} bytes)")
        else:
            print(f"  ❌ {filename} (NOT FOUND)")
            all_good = False

    return all_good


def test_python():
    """Test Python version."""
    print("\n🐍 Testing Python...")

    version = sys.version_info
    print(f"  Python {version.major}.{version.minor}.{version.micro}")

    if version.major >= 3 and version.minor >= 8:
        print(f"  ✅ Python version OK (>= 3.8)")
        return True
    else:
        print(f"  ❌ Python version too old (need >= 3.8)")
        return False


def test_imports():
    """Test required Python modules."""
    print("\n📦 Testing Python modules...")

    modules = [
        ("xml.etree.ElementTree", "XML parsing"),
        ("pathlib", "Path handling"),
        ("shutil", "File operations"),
        ("logging", "Logging"),
        ("http.server", "HTTP server"),
        ("json", "JSON handling")
    ]

    all_good = True
    for module_name, description in modules:
        try:
            __import__(module_name)
            print(f"  ✅ {module_name} ({description})")
        except ImportError:
            print(f"  ❌ {module_name} ({description}) - NOT AVAILABLE")
            all_good = False

    return all_good


def count_videos():
    """Count videos in source directory."""
    print("\n🎬 Counting videos...")

    video_source = Path(r"F:\VJ\videos converties classées par genre")

    if not video_source.exists():
        print(f"  ❌ Video directory not found: {video_source}")
        return False

    extensions = {'.mov', '.mp4', '.avi', '.mkv', '.wmv', '.flv', '.webm'}
    count = 0

    print(f"  Scanning {video_source}...")
    print(f"  (This may take a minute...)")

    for file in video_source.rglob('*'):
        if file.is_file() and file.suffix.lower() in extensions:
            count += 1

    print(f"  ✅ Found {count:,} video files")

    return True


def count_avc_files():
    """Count .avc composition files."""
    print("\n🎛️  Counting .avc files...")

    compositions_dir = Path(r"C:\Users\oscar\Documents\VJ\Resolume Arena 6\Compositions")

    if not compositions_dir.exists():
        print(f"  ❌ Compositions directory not found: {compositions_dir}")
        return False

    avc_files = list(compositions_dir.glob("*.avc"))

    if avc_files:
        print(f"  ✅ Found {len(avc_files)} .avc files:")
        for avc in sorted(avc_files)[:5]:  # Show first 5
            print(f"     - {avc.name}")
        if len(avc_files) > 5:
            print(f"     ... and {len(avc_files) - 5} more")
    else:
        print(f"  ⚠️  No .avc files found")

    return True


def main():
    """Run all tests."""
    # Set UTF-8 encoding for Windows console
    if sys.platform == 'win32':
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

    print("=" * 60)
    print("  🧪 Resolume Video Cleanup - System Test")
    print("=" * 60)
    print()

    tests = [
        ("Python", test_python),
        ("Modules", test_imports),
        ("Paths", test_paths),
        ("Files", test_files),
        ("Videos", count_videos),
        ("AVC Files", count_avc_files)
    ]

    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"\n  ❌ Error in {name} test: {e}")
            results[name] = False

    print("\n" + "=" * 60)
    print("  📊 Test Summary")
    print("=" * 60)

    for name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status}: {name}")

    print()

    if all(results.values()):
        print("  🎉 All tests passed! System is ready to use.")
        print()
        print("  Next steps:")
        print("  1. Run: start_dashboard.bat")
        print("  2. Open: http://localhost:8080")
        print("  3. Start finding videos!")
    else:
        print("  ⚠️  Some tests failed. Check the output above.")

    print("=" * 60)


if __name__ == "__main__":
    main()
