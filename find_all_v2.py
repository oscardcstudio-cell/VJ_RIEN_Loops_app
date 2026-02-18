#!/usr/bin/env python3
"""
Find all missing videos - improved search v2.
Searches by checking if ALL significant words from query appear in filename.
Also handles dots, underscores, no-spaces variants.
"""

from pathlib import Path
import sys
import codecs
import re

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
        # Normalize name: lowercase, replace dots/underscores/dashes with spaces
        name_normalized = re.sub(r'[._\-]', ' ', f.stem.lower())
        # Also include the folder path for context
        path_normalized = re.sub(r'[._\-\\]', ' ', rel.lower())
        all_videos.append({
            'name': f.name,
            'stem': f.stem,
            'name_norm': name_normalized,
            'path_norm': path_normalized,
            'path': str(f),
            'rel': rel
        })
print(f"Found {len(all_videos)} videos\n")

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


def normalize(text):
    """Normalize text for comparison."""
    t = text.lower()
    t = re.sub(r'[._\-]', ' ', t)
    # Handle accents roughly
    t = t.replace('œ', 'oe').replace('é', 'e').replace('è', 'e').replace('ê', 'e')
    t = t.replace('à', 'a').replace('â', 'a').replace('ç', 'c').replace('ô', 'o')
    t = t.replace('ù', 'u').replace('û', 'u').replace('î', 'i')
    return t


def search(query, videos):
    """
    Search for query in video list.
    Returns list of (score, video) tuples.
    """
    q = normalize(query)
    q_words = q.split()
    q_joined = q.replace(' ', '')
    results = []

    for v in videos:
        name = v['name_norm']
        name_joined = name.replace(' ', '')
        path = v['path_norm']
        score = 0

        # 1. Exact stem match
        if name.strip() == q:
            score = 100
        # 2. Joined match (no spaces): "decollage1" == "decollage 1"
        elif name_joined == q_joined:
            score = 98
        # 3. ALL words present in filename
        elif all(w in name for w in q_words):
            # Bonus if name is short (more specific match)
            word_ratio = len(q_words) / max(1, len(name.split()))
            score = 85 + word_ratio * 10
        # 4. ALL words present in full path (including folders)
        elif all(w in path for w in q_words):
            word_ratio = len(q_words) / max(1, len(path.split()))
            score = 70 + word_ratio * 10
        # 5. All but one word match in filename
        elif len(q_words) > 1:
            matching = sum(1 for w in q_words if w in name)
            if matching >= len(q_words) - 1:
                score = 60 + (matching / len(q_words)) * 15
            # Try with typo tolerance: check if any word is close
            elif matching >= len(q_words) / 2:
                score = 40 + (matching / len(q_words)) * 15

        if score > 0:
            results.append((score, v))

    results.sort(key=lambda x: x[0], reverse=True)
    return results


print("=" * 120)
print(f"  {'SEARCH TERM':<30} {'BEST MATCH':<45} {'SCORE':>5}   RELATIVE PATH")
print("=" * 120)

found_count = 0
not_found_count = 0

for term in search_terms:
    results = search(term, all_videos)

    if results and results[0][0] >= 60:
        best_score, best = results[0]
        found_count += 1
        marker = "OK" if best_score >= 80 else "??"
        print(f"  {marker} {term:<28} {best['name']:<45} {best_score:>5.0f}   {best['rel']}")

        # Show runner-ups for ambiguous matches
        if best_score < 85 and len(results) > 1:
            for alt_score, alt in results[1:3]:
                if alt_score >= 50:
                    print(f"     {'':28} {alt['name']:<45} {alt_score:>5.0f}   {alt['rel']}")
    else:
        not_found_count += 1
        print(f"  XX {term:<28} {'--- PAS TROUVE ---':<45}")
        # Show best guesses
        if results:
            for s, v in results[:2]:
                print(f"     {'':28} {v['name']:<45} {s:>5.0f}   {v['rel']}")

print("=" * 120)
print(f"\n  FOUND: {found_count}   |   NOT FOUND: {not_found_count}   |   TOTAL: {len(search_terms)}")
print()
