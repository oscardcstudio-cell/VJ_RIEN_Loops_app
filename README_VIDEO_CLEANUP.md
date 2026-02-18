# 🎬 Resolume Video Cleanup System

Système complet pour gérer le nettoyage de vidéos dans Resolume Arena 6.

## 📦 Composants

### 1. **Dashboard Web** (`video_finder_dashboard.html`)
Interface web pour trouver facilement tes vidéos même avec des fautes de frappe.

**Fonctionnalités:**
- 🔍 Recherche fuzzy (tolère les erreurs de frappe)
- ➕ Ajout/suppression de vidéos dans la liste
- 💾 Export de la liste en fichier .txt
- 📊 Statistiques en temps réel

### 2. **Serveur Backend** (`dashboard_server.py`)
Serveur Python qui scanne tes vidéos et fournit l'API de recherche.

**Fonctionnalités:**
- 📁 Scan automatique du dossier de vidéos
- 🔎 Recherche fuzzy intelligente (Levenshtein distance)
- 🌐 API REST pour le dashboard
- ⚡ Cache des résultats pour performance

### 3. **Script de Nettoyage** (`resolume_cleanup.py`)
Script qui déplace les vidéos et nettoie les fichiers .avc.

**Fonctionnalités:**
- 🗂️ Déplace les vidéos vers un dossier séparé
- 🎛️ Supprime les clips des fichiers .avc
- 💾 Backup automatique des .avc
- 📝 Logging complet

## 🚀 Guide d'Utilisation

### Méthode 1: Avec Dashboard (Recommandé)

**Étape 1: Lancer le serveur**
```bash
cd "C:\Users\oscar\Documents\VJ\machine\vj rien apps"
python dashboard_server.py
```

Le serveur va:
- Scanner tous tes vidéos (3000+ fichiers)
- Démarrer sur http://localhost:8080
- Attendre tes recherches

**Étape 2: Utiliser le dashboard**
1. Ouvre ton navigateur: **http://localhost:8080**
2. Entre le nom d'une vidéo (même approximatif):
   - "beauty" trouvera "Beauty motion.mov"
   - "beat001" trouvera "Beat 001.mov"
   - "tachyon" trouvera tout dans le dossier Tachyons
3. Clique sur les suggestions pour les ajouter
4. Clique "💾 Exporter" pour créer le fichier .txt

**Étape 3: Nettoyer Resolume**
```bash
python resolume_cleanup.py
```

Suis les instructions:
1. Fournis le fichier .txt exporté
2. Choisis quel .avc nettoyer
3. Confirme l'opération

### Méthode 2: Sans Dashboard (Manuel)

**Étape 1: Créer la liste manuellement**

Crée un fichier `mes_videos.txt`:
```
Beauty motion.mov
Beat 001.mov
video_a_supprimer.mp4
```

**Étape 2: Nettoyer**
```bash
python resolume_cleanup.py
```

## 📊 Exemple Complet

### Scénario: Supprimer des vidéos du projet "FELIX.avc"

**Terminal 1 - Serveur:**
```bash
$ python dashboard_server.py

============================================================
🎬 Resolume Video Finder Dashboard Server
============================================================
📁 Video source: F:\VJ\videos converties classées par genre
🌐 Server running on: http://localhost:8080
============================================================

🔄 Auto-scanning video directory...
✅ Found 3099 videos
```

**Navigateur - Dashboard:**
```
🔍 Recherche: "beauty"

Résultats:
✓ Beauty motion.mov (95%)
✓ Beautiful Destruction.mp4 (87%)
✓ Beauty Beast.mov (82%)

[Ajouter à la liste]

📋 Vidéos Sélectionnées: 3 vidéos
[💾 Exporter]

→ Fichier créé: videos_to_remove_2026-02-15T14-30-22.txt
```

**Terminal 2 - Nettoyage:**
```bash
$ python resolume_cleanup.py

==================================================
    Resolume Video Cleanup Tool
==================================================

Enter path to text file: videos_to_remove_2026-02-15T14-30-22.txt
Found 3 filenames

Available .avc files:
1. example.avc
2. FELIX.avc
3. dirty epic LA.avc

Select .avc file: 2
Selected: FELIX.avc

Searching for videos...
✓ Found: F:\VJ\videos converties classées par genre\animation\Beauty motion.mov
✓ Found: F:\VJ\videos converties classées par genre\clips\Beautiful Destruction.mp4
✓ Found: F:\VJ\videos converties classées par genre\horror\Beauty Beast.mov

Analyzing FELIX.avc...
Found 3 clips referencing these videos.

Summary:
- Files to move: 3/3
- Clips to remove: 3
- Backup will be created: FELIX.avc.backup_20260215_143022

Proceed with cleanup? (yes/no): yes

Creating backup...
Moving files...
  Beauty motion.mov → F:\VJ\_removed_videos\Beauty motion.mov
  Beautiful Destruction.mp4 → F:\VJ\_removed_videos\Beautiful Destruction.mp4
  Beauty Beast.mov → F:\VJ\_removed_videos\Beauty Beast.mov

Updating FELIX.avc...
  Removed clip at Layer 1, Column 3
  Removed clip at Layer 2, Column 5
  Removed clip at Layer 0, Column 7

✓ Cleanup complete!
Files moved: 3
Clips removed: 3
Log saved: resolume_cleanup_20260215_143022.log
```

## 🎯 API Endpoints (Pour Développeurs)

Si tu veux intégrer avec d'autres outils:

```bash
# Statut du serveur
GET http://localhost:8080/api/status

# Scanner les vidéos
GET http://localhost:8080/api/scan

# Rechercher
GET http://localhost:8080/api/search?q=beauty&limit=10
```

## 📁 Structure des Fichiers

```
C:\Users\oscar\Documents\VJ\machine\vj rien apps\
├── dashboard_server.py           # Serveur backend
├── video_finder_dashboard.html   # Interface web
├── resolume_cleanup.py           # Script de nettoyage
├── example_remove_list.txt       # Exemple de liste
└── README_VIDEO_CLEANUP.md       # Ce fichier

Entrée:
F:\VJ\videos converties classées par genre\  # Tes vidéos (3099 fichiers)

Sortie:
F:\VJ\_removed_videos\                       # Vidéos déplacées
C:\Users\oscar\Documents\VJ\Resolume Arena 6\Compositions\
├── FELIX.avc                                # Fichier nettoyé
└── FELIX.avc.backup_20260215_143022        # Backup auto
```

## ⚙️ Configuration

Pour changer les dossiers par défaut, édite les fichiers:

**dashboard_server.py:**
```python
VIDEO_SOURCE_DIR = Path(r"F:\VJ\videos converties classées par genre")
PORT = 8080
```

**resolume_cleanup.py:**
```python
DEFAULT_VIDEO_SOURCE = r"F:\VJ\videos converties classées par genre"
DEFAULT_DESTINATION = r"F:\VJ\_removed_videos"
COMPOSITIONS_DIR = r"C:\Users\oscar\Documents\VJ\Resolume Arena 6\Compositions"
```

## 🛡️ Sécurité

- ✅ **Aucune suppression définitive** - tout est déplacé, jamais supprimé
- ✅ **Backup automatique** des .avc avant modification
- ✅ **Logs détaillés** de toutes les opérations
- ✅ **Preview** avant exécution
- ✅ **Confirmation** requise

## 🐛 Dépannage

### Le serveur ne démarre pas
```bash
# Vérifie que Python est installé
python --version

# Vérifie que le port 8080 est libre
netstat -ano | findstr :8080
```

### Le dashboard ne trouve pas de vidéos
1. Vérifie que le serveur est lancé
2. Ouvre http://localhost:8080/api/status
3. Vérifie le chemin dans `VIDEO_SOURCE_DIR`

### Le nettoyage ne trouve pas les vidéos
1. Vérifie les noms exacts des fichiers
2. Utilise le dashboard pour vérifier l'orthographe
3. Regarde le log pour voir ce qui a été trouvé

## 💡 Astuces

### Recherche Fuzzy
Le système est très tolérant:
- "beat 1" trouvera "Beat 001.mov"
- "beuaty" trouvera "Beauty motion.mov"
- "tachon" trouvera tout dans "Tachyons/"

### Performance
Le scan initial peut prendre 1-2 minutes pour 3000+ vidéos.
Après, la recherche est instantanée grâce au cache.

### Workflows
1. **Nettoyage rapide**: Utilise le dashboard, exporte, nettoie
2. **Batch processing**: Crée plusieurs listes pour différents .avc
3. **Backup**: Tous les .avc sont backupés automatiquement

## 📞 Support

En cas de problème, regarde les logs:
- `resolume_cleanup_YYYYMMDD_HHMMSS.log` - Logs du nettoyage
- Console du serveur - Logs de recherche

## 🎉 Enjoy!

Ce système te fait gagner des heures de travail manuel!
Plus besoin de chercher chaque vidéo à la main dans Resolume.
