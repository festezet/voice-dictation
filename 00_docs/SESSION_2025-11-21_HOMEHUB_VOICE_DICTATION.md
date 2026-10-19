# Session 2025-11-21 : HomeHub et Voice Dictation

## Objectifs de la session
1. Ajouter Voice Dictation dans HomeHub (Scripts & Applications)
2. Corriger l'affichage du monitoring des disques
3. Reorganiser les disques pour comparaison visuelle

## Modifications effectuees

### 1. Voice Dictation dans HomeHub

**Ajouts :**
- Carte "Voice Dictation" dans l'onglet Local > Scripts & Applications
- Route `/api/launch/voice_dictation` dans docker_control_server.py
- Script `start_voice_dictation.sh` modifie pour ouvrir un terminal graphique

**Fichiers modifies :**
- `/data/projects/infrastructure/HomeHub.html` (ligne ~1395)
- `/data/projects/infrastructure/scripts/docker_control_server.py` (ligne ~206)
- `/data/projects/infrastructure/scripts/start_voice_dictation.sh`

### 2. Reorganisation du monitoring disques

**Nouvelle structure :**
```
Section 1 : Systeme (SDD vs SDB)
+------------------------+    +------------------------+
| SDD - Systeme Principal|    | SDB - Backup Systeme   |
| / (root)    60GB/140G  |    | root backup  ~60GB/143G|
| /home       5GB/140G   |    | home backup  ~5GB/143G |
+------------------------+    +------------------------+

Section 2 : Data (SDA vs SDC)
+------------------------+    +------------------------+
| SDA - LVM Data         |    | SDC - Backup Data      |
| /data/projects 19G/200G|    | /backup/projects       |
| /data/docker   13G/300G|    | /backup/docker         |
| /data/media   318G/400G|    | /backup/media          |
+------------------------+    +------------------------+
```

**Caracteristiques :**
- Comparaison cote a cote pour chaque paire
- Barres de progression synchronisees (SDB = meme % que SDD)
- Boot EFI supprime de l'affichage
- Donnees dynamiques via API `/api/disks`
- Rafraichissement automatique au chargement de la page

### 3. Corrections JavaScript

**Ajouts dans HomeHub.html :**
- Appel `refreshDiskUsage()` au chargement initial (DOMContentLoaded)
- Mise a jour SDB basee sur les donnees de SDD pour comparaison visuelle
- Le "~" indique estimation (SDB non monte)

## Applications mises a jour

### HomeHub (http://localhost:9999/)
- **Onglet Local** : Ajout Voice Dictation dans Scripts & Applications
- **Onglet System Monitor** : Reorganisation stockage avec comparaison

### Voice Dictation
- **Script** : `/data/projects/infrastructure/scripts/voice_dictation.py`
- **Lanceur** : `/data/projects/infrastructure/scripts/start_voice_dictation.sh`
- **Acces** : Via HomeHub > Local > Scripts & Applications > Voice Dictation
- **Fonctionnalites** :
  - F9 : Demarrer/Arreter enregistrement
  - F10 : Quitter proprement
  - Copie automatique dans presse-papier
  - Log des transcriptions dans `/data/projects/infrastructure/logs/voice_transcriptions.jsonl`

### docker_control_server.py
- **Port** : 9999
- **Nouvelles routes** :
  - `POST /api/launch/voice_dictation` : Lance Voice Dictation dans terminal

## Fichiers crees/modifies

### Crees
- `/data/projects/infrastructure/docs/SESSION_2025-11-21_HOMEHUB_VOICE_DICTATION.md`

### Modifies
- `/data/projects/infrastructure/HomeHub.html`
- `/data/projects/infrastructure/scripts/docker_control_server.py`
- `/data/projects/infrastructure/scripts/start_voice_dictation.sh`
- `/data/projects/infrastructure/.claude/SYSTEM_STATE.md`

## Tests effectues
- [x] Voice Dictation se lance depuis HomeHub
- [x] Monitoring disques affiche les bonnes donnees
- [x] Comparaison visuelle SDD/SDB fonctionne
- [x] Comparaison visuelle SDA/SDC fonctionne
- [x] API `/api/disks` retourne toutes les donnees

## Commandes utiles

```bash
# Lancer le serveur HomeHub
cd /data/projects/infrastructure/scripts
python3 docker_control_server.py

# Acceder a HomeHub
firefox http://localhost:9999/

# Lancer Voice Dictation manuellement
/data/projects/infrastructure/scripts/start_voice_dictation.sh

# Verifier l'API disques
curl -s http://localhost:9999/api/disks | python3 -m json.tool
```

---
*Session documentee le 2025-11-21*
