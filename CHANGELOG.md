# 📝 Changelog - Resolume Video Cleanup

## Version 2.0 - 2026-02-16

### ✨ Nouvelles Fonctionnalités

#### 🗂️ Préservation de la Structure des Dossiers
- **Avant**: Toutes les vidéos étaient déplacées dans un seul dossier plat
- **Maintenant**: La structure originale est préservée!

**Exemple:**
```
Source:
F:\VJ\videos converties classées par genre\
├── animation\
│   └── Beauty motion.mov
├── clips\
│   └── Beat 001.mov
└── horror\
    └── scary_video.mp4

Destination (NOUVEAU):
F:\VJ\_removed_videos\
├── animation\
│   └── Beauty motion.mov
├── clips\
│   └── Beat 001.mov
└── horror\
    └── scary_video.mp4
```

#### ✅ Vérification des Chemins
- Affiche **tous les fichiers trouvés** avec leur chemin relatif
- Affiche **tous les fichiers non trouvés**
- Demande confirmation si des fichiers manquent
- Tu peux choisir de continuer ou d'annuler

**Exemple d'affichage:**
```
📋 Vérification des fichiers:
══════════════════════════════════════════════════

✅ Trouvés (3/5):
  ✓ Beauty motion.mov
    └─ animation\Beauty motion.mov
  ✓ Beat 001.mov
    └─ clips\Beat 001.mov
  ✓ scary_video.mp4
    └─ horror\scary_video.mp4

❌ Non trouvés (2):
  ✗ video_inexistante.mov
  ✗ autre_fichier.mp4

⚠️  Attention: Certains fichiers n'ont pas été trouvés!
Continuer quand même? (yes/no):
```

#### 📂 Import de Fichier .txt dans le Dashboard
- Nouveau bouton **"📂 Importer un fichier .txt"** dans le dashboard
- Charge directement ta liste existante
- Ajoute tous les noms à la liste de sélection

#### 🎯 Configuration par Défaut
- **Chemin Resolume**: `C:\Users\oscar\Documents\Resolume Arena\Compositions`
- **Fichier .avc par défaut**: `NAME 10.24_03.avc`
- Il suffit d'appuyer sur Enter pour sélectionner le fichier par défaut!

### 🔧 Améliorations

- Meilleur affichage des chemins relatifs pendant le déplacement
- Messages plus clairs et informatifs
- Gestion améliorée des erreurs
- Logging plus détaillé avec les structures de dossiers

### 📚 Documentation

- Nouveau fichier: `UTILISATION_RAPIDE.txt`
- Nouveau fichier: `CHANGELOG.md` (ce fichier)
- Mise à jour de: `README_VIDEO_CLEANUP.md`

## Version 1.0 - 2026-02-15

### Fonctionnalités Initiales

- Dashboard web avec recherche fuzzy
- Serveur Python backend
- Script de nettoyage Resolume
- Export/Import de listes
- Backup automatique des .avc
- Déplacement sécurisé des fichiers
