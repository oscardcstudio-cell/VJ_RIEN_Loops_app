#!/usr/bin/env python3
"""
Find all missing videos with expanded fuzzy search.
Searches with dots, without spaces, partial matches, etc.
"""

from pathlib import Path
import sys
import codecs

if sys.platform == 'win32':
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

VIDEO_SOURCE = Path(r"F:\VJ\videos converties classées par genre")
VIDEO_EXTENSIONS = {'.mov', '.mp4', '.avi', '.mkv', '.wmv', '.flv', '.webm'}

# Build index of all videos once
print("Scanning all videos...")
all_videos = []
for f in VIDEO_SOURCE.rglob('*'):
    if f.is_file() and f.suffix.lower() in VIDEO_EXTENSIONS:
        rel = str(f.relative_to(VIDEO_SOURCE))
        all_videos.append({
            'name': f.name,
            'name_lower': f.name.lower(),
            'name_no_ext': f.stem.lower(),
            'name_no_spaces': f.stem.lower().replace(' ', '').replace('.', '').replace('_', ''),
            'path': str(f),
            'rel': rel
        })
print(f"Found {len(all_videos)} videos\n")

# Read search terms
search_terms = [
    "gun man", "suicide", "christ bad lieutnant", "tape pied", "inquisition nonne",
    "charnier", "combat de teub", "physique total tark", "irreversible extincteur",
    "red sbeul climax", "gozu pssy hand", "douche carrie", "mama killers",
    "jesus carrie", "eat fœtus", "naissance", "exorcist mieux", "ey blow scanners",
    "violated angels", "chien mord", "old gay mov", "gangbang Church",
    "total black magic", "cercueil viol", "salo 120 total", "nekromantik total",
    "baise cadavre", "meuf avec cadavre", "angel heart blood", "dicks pics",
    "lorna boufcul", "lorna gode", "impossible breast", "poupée", "love totale",
    "Ldick", "nympho total", "wait for dick", "bain de sang", "malformée nonne",
    "nonnes sadoux", "nonne coiffeuse", "nonne martyrisée", "tarée nonne",
    "mechant garçon", "face cam nonne", "nonnes sado", "nonne nympho",
    "nonnes total", "baise nonne", "3some", "2some", "slow solo", "pink love",
    "sacred flesh tot", "Lsecoue nonne", "loup vieux gueule", "horse",
    "talk napoleon", "archangel", "fear of moon", "electrik_chair7", "orgie 74",
    "cruxifix nonne", "garçons_fleurs", "decollage 1"
]


def score(query, video):
    """Score a video against a query. Higher = better match."""
    q = query.lower().replace('.', ' ').strip()
    q_no_spaces = q.replace(' ', '').replace('.', '').replace('_', '')
    name = video['name_lower']
    name_no_ext = video['name_no_ext']
    name_clean = video['name_no_spaces']

    # Exact filename match
    if name_no_ext == q:
        return 100

    # Exact match without spaces/dots
    if name_clean == q_no_spaces:
        return 98

    # Name contains all query words
    words = q.split()
    if all(w in name_no_ext for w in words):
        return 95

    # Name contains all query words without spaces
    if all(w in name_clean for w in [w.replace(' ', '') for w in words]):
        return 90

    # Query is contained in name
    if q in name_no_ext:
        return 88

    # Query without spaces is contained in name without spaces
    if q_no_spaces in name_clean:
        return 85

    # Partial: most words match
    matching_words = sum(1 for w in words if w in name_no_ext)
    if len(words) > 1 and matching_words >= len(words) - 1:
        return 75 + (matching_words / len(words)) * 10

    # Partial: at least half the words match
    if len(words) > 1 and matching_words >= len(words) / 2:
        return 60 + (matching_words / len(words)) * 10

    # Single word contained
    if len(words) == 1 and q in name_no_ext:
        return 80

    # Any significant word match (for short queries)
    if any(w in name_no_ext for w in words if len(w) > 3):
        return 50

    return 0


print("=" * 100)
print(f"{'SEARCH TERM':<30} {'BEST MATCH':<50} {'SCORE':>5}  PATH")
print("=" * 100)

for term in search_terms:
    # Score all videos
    scored = []
    for v in all_videos:
        s = score(term, v)
        if s > 0:
            scored.append((s, v))

    scored.sort(key=lambda x: x[0], reverse=True)

    if scored and scored[0][0] >= 50:
        best = scored[0]
        s, v = best
        marker = "✅" if s >= 80 else "⚠️"
        print(f"{marker} {term:<28} {v['name']:<50} {s:>5}  {v['rel']}")

        # Show alternatives if score is low
        if s < 80 and len(scored) > 1:
            for alt_s, alt_v in scored[1:3]:
                if alt_s >= 40:
                    print(f"   {'':28} {alt_v['name']:<50} {alt_s:>5}  {alt_v['rel']}")
    else:
        print(f"❌ {term:<28} {'--- NOT FOUND ---':<50}")
        # Show best guesses anyway
        if scored:
            for alt_s, alt_v in scored[:3]:
                print(f"   {'':28} {alt_v['name']:<50} {alt_s:>5}  {alt_v['rel']}")

print("\n" + "=" * 100)
