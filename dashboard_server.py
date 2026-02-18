#!/usr/bin/env python3
"""
Dashboard Server for Resolume Video Finder

This server scans the video directory and provides a web API
for fuzzy search functionality.
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import urllib.parse
from datetime import datetime
import shutil
import xml.etree.ElementTree as ET
import sys


# Configuration
VIDEO_SOURCE_DIR = Path(r"F:\VJ\videos converties classées par genre")
DESTINATION_DIR = Path(r"F:\VJ\_removed_videos")
COMPOSITIONS_DIR = Path(r"C:\Users\oscar\Documents\Resolume Arena\Compositions")
DEFAULT_AVC_FILE = "NAME 10.24_03.avc"
PORT = 8080


class VideoFinderHandler(SimpleHTTPRequestHandler):
    """Custom HTTP handler for video finder dashboard."""

    # Cache for video database
    video_cache = None
    cache_timestamp = None

    def do_GET(self):
        """Handle GET requests."""
        # Parse URL
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        # API endpoints
        if path == '/api/scan':
            self.handle_scan()
        elif path == '/api/search':
            self.handle_search(parsed_path.query)
        elif path == '/api/status':
            self.handle_status()
        elif path == '/' or path == '/index.html':
            # Serve the dashboard HTML
            self.serve_dashboard()
        else:
            # Serve static files normally
            super().do_GET()

    def do_POST(self):
        """Handle POST requests."""
        # Parse URL
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == '/api/cleanup':
            self.handle_cleanup()
        else:
            self.send_error(404, "Endpoint not found")

    def serve_dashboard(self):
        """Serve the dashboard HTML file."""
        try:
            dashboard_path = Path(__file__).parent / 'video_finder_dashboard.html'
            with open(dashboard_path, 'rb') as f:
                content = f.read()

            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', len(content))
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f"Error serving dashboard: {e}")

    def handle_scan(self):
        """Scan video directory and build database."""
        try:
            print(f"\n🔍 Scanning {VIDEO_SOURCE_DIR}...")

            if not VIDEO_SOURCE_DIR.exists():
                self.send_json_response({
                    'error': f'Directory not found: {VIDEO_SOURCE_DIR}',
                    'status': 'error'
                }, 404)
                return

            # Scan for video files
            video_extensions = {'.mov', '.mp4', '.avi', '.mkv', '.wmv', '.flv', '.webm'}
            videos = []

            for video_file in VIDEO_SOURCE_DIR.rglob('*'):
                if video_file.is_file() and video_file.suffix.lower() in video_extensions:
                    # Get relative path from source directory
                    rel_path = video_file.relative_to(VIDEO_SOURCE_DIR)
                    videos.append({
                        'filename': video_file.name,
                        'path': str(video_file),
                        'relative_path': str(rel_path),
                        'size': video_file.stat().st_size,
                        'modified': video_file.stat().st_mtime
                    })

            # Cache the results
            VideoFinderHandler.video_cache = videos
            VideoFinderHandler.cache_timestamp = datetime.now()

            print(f"✅ Found {len(videos)} videos")

            self.send_json_response({
                'status': 'success',
                'count': len(videos),
                'timestamp': VideoFinderHandler.cache_timestamp.isoformat()
            })

        except Exception as e:
            print(f"❌ Error scanning: {e}")
            self.send_json_response({
                'error': str(e),
                'status': 'error'
            }, 500)

    def handle_search(self, query_string):
        """Handle search request with fuzzy matching."""
        try:
            # Parse query parameters
            params = urllib.parse.parse_qs(query_string)
            search_term = params.get('q', [''])[0]
            limit = int(params.get('limit', ['10'])[0])

            if not search_term:
                self.send_json_response({
                    'error': 'Missing search query parameter "q"',
                    'status': 'error'
                }, 400)
                return

            # Check if cache exists
            if not VideoFinderHandler.video_cache:
                self.send_json_response({
                    'error': 'Database not loaded. Call /api/scan first.',
                    'status': 'error',
                    'hint': 'Visit /api/scan to build the video database'
                }, 400)
                return

            print(f"🔎 Searching for: '{search_term}'")

            # Perform fuzzy search
            results = self.fuzzy_search(search_term, limit)

            self.send_json_response({
                'status': 'success',
                'query': search_term,
                'count': len(results),
                'results': results
            })

        except Exception as e:
            print(f"❌ Search error: {e}")
            self.send_json_response({
                'error': str(e),
                'status': 'error'
            }, 500)

    def handle_status(self):
        """Return server status."""
        cache_info = {
            'loaded': VideoFinderHandler.video_cache is not None,
            'count': len(VideoFinderHandler.video_cache) if VideoFinderHandler.video_cache else 0,
            'timestamp': VideoFinderHandler.cache_timestamp.isoformat() if VideoFinderHandler.cache_timestamp else None
        }

        self.send_json_response({
            'status': 'online',
            'cache': cache_info,
            'video_source': str(VIDEO_SOURCE_DIR)
        })

    def fuzzy_search(self, query, limit=10):
        """
        Perform fuzzy search on video database.

        Args:
            query: Search query
            limit: Maximum number of results

        Returns:
            List of matching videos with scores
        """
        query_lower = query.lower()
        results = []

        for video in VideoFinderHandler.video_cache:
            filename = video['filename']
            score = self.calculate_similarity(query, filename)

            if score > 30:  # Only include reasonably similar results
                results.append({
                    'filename': filename,
                    'path': video['path'],
                    'score': round(score, 2)
                })

        # Sort by score descending
        results.sort(key=lambda x: x['score'], reverse=True)

        return results[:limit]

    @staticmethod
    def calculate_similarity(search, filename):
        """
        Calculate similarity score between search term and filename.

        Returns:
            Float score from 0-100
        """
        search_lower = search.lower()
        filename_lower = filename.lower()

        # Exact match
        if filename_lower == search_lower:
            return 100

        # Contains exact substring
        if search_lower in filename_lower:
            return 95

        # Remove extension and check
        filename_no_ext = filename_lower.rsplit('.', 1)[0]
        if search_lower in filename_no_ext:
            return 90

        # Levenshtein distance
        distance = VideoFinderHandler.levenshtein_distance(search, filename)
        max_len = max(len(search), len(filename))
        similarity = ((max_len - distance) / max_len) * 85

        return max(0, similarity)

    @staticmethod
    def levenshtein_distance(s1, s2):
        """Calculate Levenshtein distance between two strings."""
        if len(s1) < len(s2):
            return VideoFinderHandler.levenshtein_distance(s2, s1)

        if len(s2) == 0:
            return len(s1)

        previous_row = range(len(s2) + 1)
        for i, c1 in enumerate(s1):
            current_row = [i + 1]
            for j, c2 in enumerate(s2):
                # Cost of insertions, deletions, or substitutions
                insertions = previous_row[j + 1] + 1
                deletions = current_row[j] + 1
                substitutions = previous_row[j] + (c1.lower() != c2.lower())
                current_row.append(min(insertions, deletions, substitutions))
            previous_row = current_row

        return previous_row[-1]

    def handle_cleanup(self):
        """Handle cleanup request - move files and update AVC."""
        try:
            # Read POST data
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))

            filenames = data.get('filenames', [])
            avc_file = data.get('avcFile', DEFAULT_AVC_FILE)

            if not filenames:
                self.send_json_response({
                    'error': 'No filenames provided',
                    'status': 'error'
                }, 400)
                return

            print(f"\n🚀 Starting cleanup...")
            print(f"   Files to process: {len(filenames)}")
            print(f"   AVC file: {avc_file}")

            # Find video files
            found_videos = {}
            not_found = []

            for filename in filenames:
                matches = list(VIDEO_SOURCE_DIR.rglob(filename))
                if not matches and sys.platform == 'win32':
                    for file in VIDEO_SOURCE_DIR.rglob('*'):
                        if file.is_file() and file.name.lower() == filename.lower():
                            matches.append(file)
                            break

                if matches:
                    found_videos[filename] = matches[0]
                else:
                    not_found.append(filename)

            if not found_videos:
                self.send_json_response({
                    'error': 'No files found',
                    'status': 'error',
                    'not_found': not_found
                }, 404)
                return

            # Move files preserving structure
            DESTINATION_DIR.mkdir(parents=True, exist_ok=True)
            moved_files = []

            for filename, source_path in found_videos.items():
                try:
                    rel_path = source_path.relative_to(VIDEO_SOURCE_DIR)
                except ValueError:
                    rel_path = Path(source_path.name)

                dest_path = DESTINATION_DIR / rel_path
                dest_path.parent.mkdir(parents=True, exist_ok=True)

                shutil.move(str(source_path), str(dest_path))
                moved_files.append({
                    'filename': filename,
                    'from': str(source_path),
                    'to': str(dest_path),
                    'relative_path': str(rel_path)
                })
                print(f"   ✓ Moved: {filename} → {rel_path}")

            # Update AVC file
            avc_path = COMPOSITIONS_DIR / avc_file
            clips_removed = 0

            if avc_path.exists():
                # Backup
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = avc_path.with_suffix(f'.avc.backup_{timestamp}')
                shutil.copy2(avc_path, backup_path)

                # Parse and modify XML
                tree = ET.parse(avc_path)
                root = tree.getroot()

                video_paths_str = {str(p).lower() if sys.platform == 'win32' else str(p)
                                  for p in found_videos.values()}

                for parent in root.iter():
                    clips_to_remove = []
                    for clip in parent.findall('Clip'):
                        for video_file in clip.iter('VideoFile'):
                            file_path = video_file.get('value', '')
                            file_path_compare = file_path.lower() if sys.platform == 'win32' else file_path

                            if file_path_compare in video_paths_str:
                                clips_to_remove.append(clip)
                                break

                    for clip in clips_to_remove:
                        parent.remove(clip)
                        clips_removed += 1

                tree.write(avc_path, encoding='utf-8', xml_declaration=True)
                print(f"   ✓ Removed {clips_removed} clips from {avc_file}")

            self.send_json_response({
                'status': 'success',
                'moved': len(moved_files),
                'not_found': not_found,
                'clips_removed': clips_removed,
                'files': moved_files,
                'backup': str(backup_path) if avc_path.exists() else None
            })

        except Exception as e:
            print(f"   ❌ Error: {e}")
            self.send_json_response({
                'error': str(e),
                'status': 'error'
            }, 500)

    def send_json_response(self, data, status=200):
        """Send JSON response."""
        response = json.dumps(data, indent=2, ensure_ascii=False)
        response_bytes = response.encode('utf-8')

        self.send_response(status)
        self.send_header('Content-type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', len(response_bytes))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(response_bytes)

    def log_message(self, format, *args):
        """Custom log format."""
        print(f"[{self.log_date_time_string()}] {format % args}")


def main():
    """Start the server."""
    print("=" * 60)
    print("🎬 Resolume Video Finder Dashboard Server")
    print("=" * 60)
    print(f"📁 Video source: {VIDEO_SOURCE_DIR}")
    print(f"🌐 Server running on: http://localhost:{PORT}")
    print(f"📊 Dashboard: http://localhost:{PORT}/")
    print(f"🔧 API endpoints:")
    print(f"   - GET /api/status  - Server status")
    print(f"   - GET /api/scan    - Scan video directory")
    print(f"   - GET /api/search?q=QUERY - Search videos")
    print("=" * 60)
    print("\n💡 Instructions:")
    print("1. Ouvre http://localhost:8080 dans ton navigateur")
    print("2. Le serveur va scanner automatiquement tes vidéos")
    print("3. Utilise la recherche fuzzy pour trouver tes vidéos")
    print("4. Exporte la liste pour l'utiliser avec resolume_cleanup.py")
    print("\n⚠️  Appuie sur Ctrl+C pour arrêter le serveur\n")

    try:
        server = HTTPServer(('localhost', PORT), VideoFinderHandler)

        # Auto-scan on startup
        print("🔄 Auto-scanning video directory...")
        print("   (Cela peut prendre quelques minutes...)\n")

        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Serveur arrêté!")
    except Exception as e:
        print(f"\n❌ Erreur: {e}")


if __name__ == "__main__":
    main()
