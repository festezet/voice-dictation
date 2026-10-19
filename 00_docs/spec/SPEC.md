# SPEC — Voice Dictation (PRJ-023)

> Version : 1.0 | Date : 2026-03-18 | Auteur : Claude Code (auto-generated)

## 1. Vision & Contexte

### 1.1 Objectif

Système complet de dictée vocale avec transcription GPU permettant de transformer la voix en texte dans différents contextes d'utilisation :
- Communication avec Claude Code via micro
- Dictée universelle avec injection automatique dans n'importe quelle application
- Interface graphique pour transcription avec historique

### 1.2 Contexte

Consolidation de plusieurs scripts d'enregistrement vocal éparpillés dans l'infrastructure. Le projet unifie trois modes d'utilisation complémentaires partageant la même stack de transcription (Whisper GPU sur localhost:9001).

**Serveur Whisper** : Container Docker existant exposant l'API OpenAI-compatible sur port 9001 (faster-whisper avec accélération GPU GTX 1080).

### 1.3 Utilisateurs cibles

- **Fabrice** : Input vocal pour Claude Code, dictée universelle pendant coding
- **Usage générique** : Toute application nécessitant de la transcription vocale rapide et locale

## 2. Stack Technique

| Composant | Technologie | Version/Source |
|-----------|-------------|----------------|
| **Backend** | Python 3 | 3.10+ |
| **Transcription** | Whisper GPU API | Docker localhost:9001 |
| **Modèle** | faster-whisper | base (rapide) / large-v3 (précis) |
| **Audio capture** | PyAudio + sounddevice | pip |
| **Hotkeys** | pynput | pip |
| **GUI** | Tkinter | stdlib |
| **Clipboard** | xclip / xsel | apt |
| **Keyboard injection** | xdotool | apt |
| **Notifications** | notify-send | apt (libnotify-bin) |
| **Format logs** | JSON Lines (.jsonl) | stdlib |

## 3. Architecture

### 3.1 Vue d'ensemble

```
┌─────────────────────────────────────────────────────────┐
│                   Voice Dictation (PRJ-023)             │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────────┐  ┌──────────────────┐            │
│  │ claude_voice_    │  │ voice_dictation  │            │
│  │    input.py      │  │      .py         │            │
│  │  (364 lignes)    │  │  (390 lignes)    │            │
│  │                  │  │                  │            │
│  │ Ctrl+Space       │  │ F9 = record      │            │
│  │ Auto-inject      │  │ F10 = quit       │            │
│  │ Claude terminal  │  │ Auto-type text   │            │
│  └────────┬─────────┘  └────────┬─────────┘            │
│           │                     │                       │
│           │   ┌─────────────────┴─────────────────┐    │
│           │   │  voice_dictation_gui.py           │    │
│           │   │  (443 lignes)                     │    │
│           │   │                                   │    │
│           │   │  Tkinter GUI                      │    │
│           │   │  Start/Stop buttons               │    │
│           │   │  Visual logs                      │    │
│           └───┴─────────────┬──────────────────────┘    │
│                             │                           │
│                             ▼                           │
│              ┌──────────────────────────────┐           │
│              │   Whisper GPU API            │           │
│              │   http://localhost:9001      │           │
│              │   /v1/audio/transcriptions   │           │
│              │   (Docker container)         │           │
│              └──────────────┬───────────────┘           │
│                             │                           │
│                             ▼                           │
│              ┌──────────────────────────────┐           │
│              │   Outputs                    │           │
│              │  - Clipboard (xclip)         │           │
│              │  - Keyboard injection        │           │
│              │  - Log file (.jsonl)         │           │
│              └──────────────────────────────┘           │
└─────────────────────────────────────────────────────────┘
```

### 3.2 Structure des fichiers

```
voice-dictation/
├── claude_voice_input.py           # Mode 1: Input Claude Code (364 lignes)
├── voice_dictation.py              # Mode 2: CLI avec hotkeys (390 lignes)
├── voice_dictation_gui.py          # Mode 3: Interface Tkinter (443 lignes)
├── main.py                         # (vide, legacy)
├── 20_scripts/
│   ├── start_claude_voice_input.sh         # Lanceur mode 1 (gnome-terminal)
│   ├── start_voice_dictation.sh            # Lanceur mode 2
│   ├── start_voice_dictation_debug.sh      # Version debug
│   ├── manage_voice_input_autostart.sh     # Gestion autostart/systemd
│   └── launch_gui_detached.py              # Lanceur GUI détaché
├── 30_data/                           # (vide, réservé pour config future)
├── 00_docs/
│   └── spec/
│       └── SPEC.md                 # Ce fichier
├── tests/                          # (vide)
├── requirements.txt                # (minimal, 1 ligne)
└── README.md                       # Documentation utilisateur
```

## 4. Fonctionnalités

### 4.1 Mode 1 : Claude Voice Input (`claude_voice_input.py`)

**Cas d'usage** : Communiquer avec Claude Code via micro au lieu de taper au clavier.

**Fonctionnalités** :
- Hotkey global : `Ctrl+Space` (maintenir pour enregistrer)
- Son de feedback (beep) au début d'enregistrement
- Transcription via Whisper GPU
- Injection directe dans le terminal Claude Code (xdotool)
- Option `AUTO_SEND` : si True, envoie automatiquement ; si False, attend Enter manuel
- Notifications desktop (notify-send)
- Log dans `/data/projects/infrastructure/logs/claude_voice_input.log`
- **Autostart** : lance automatiquement au démarrage de la session Linux via `.desktop` entry

**Périphériques audio** :
- Device None (défaut système) ou spécifique
- Output device 9 (pulse) pour le beep

**Modèle Whisper** : `Systran/faster-whisper-base` (rapide, ~1s chargement)

### 4.2 Mode 2 : CLI avec Hotkeys (`voice_dictation.py`)

**Cas d'usage** : Dictée universelle avec injection dans n'importe quelle application active.

**Fonctionnalités** :
- Hotkeys globaux :
  - `F9` : démarrer/arrêter enregistrement
  - `F10` : quitter proprement
  - `Echap` : quitter
- Auto-typing du texte transcrit à la position du curseur (xdotool)
- Copie automatique dans presse-papier (xclip/xsel)
- Log JSON Lines : `/data/projects/infrastructure/logs/voice_transcriptions.jsonl`
- Feedback visuel dans terminal (couleurs)

**Audio device** : 4 (C270 HD WEBCAM)

**Format log** :
```json
{
  "timestamp": "2026-03-18T14:32:15.123456",
  "date": "2026-03-18",
  "time": "14:32:15",
  "text": "Texte transcrit",
  "model": "Systran/faster-whisper-base",
  "source": "voice_dictation"
}
```

### 4.3 Mode 3 : Interface GUI (`voice_dictation_gui.py`)

**Cas d'usage** : Transcription avec interface visuelle, historique, sélection device audio.

**Fonctionnalités** :
- Interface Tkinter dark theme (`#1a1a2e`)
- Boutons Start/Stop Recording
- Sélecteur de périphérique audio (combobox)
- Option modèle : base (rapide) ou large-v3 (précis)
- Zone de texte scrollable pour historique transcriptions
- Boutons d'action :
  - Copy to Clipboard
  - Clear Text
  - List Audio Devices
  - Quit
- Raccourcis clavier :
  - `Space` : toggle recording
  - `Echap` : quitter
- Status bar : état Whisper API, dernier message
- Logs JSON Lines : même fichier que mode CLI

**Audio device** : 4 (C270 HD WEBCAM) par défaut, modifiable via combobox

### 4.4 Gestion du démarrage automatique

**Script** : `manage_voice_input_autostart.sh`

**Commandes** :
```bash
# Statut
./scripts/manage_voice_input_autostart.sh status

# Activer desktop entry
./scripts/manage_voice_input_autostart.sh enable

# Désactiver desktop entry
./scripts/manage_voice_input_autostart.sh disable

# Activer systemd user service
./scripts/manage_voice_input_autostart.sh enable-systemd

# Désactiver systemd
./scripts/manage_voice_input_autostart.sh disable-systemd
```

**Desktop entry** : `~/.config/autostart/claude-voice-input.desktop` (activé par défaut)

**Systemd service** : `~/.config/systemd/user/claude-voice-input.service` (optionnel)

## 5. API / Interfaces

### 5.1 Whisper GPU API

**Endpoint** : `http://localhost:9001/v1/audio/transcriptions`

**Méthode** : `POST` (multipart/form-data)

**Paramètres** :
- `file` : fichier audio WAV (16kHz mono)
- `model` : `Systran/faster-whisper-base` ou `Systran/faster-whisper-large-v3`

**Réponse** :
```json
{
  "text": "Texte transcrit"
}
```

**Timeout** : 60 secondes

### 5.2 Logs transcriptions

**Fichier** : `/data/projects/infrastructure/logs/voice_transcriptions.jsonl`

**Format** : 1 ligne JSON par transcription (JSON Lines)

**Champs** :
- `timestamp` : ISO 8601
- `date` : YYYY-MM-DD
- `time` : HH:MM:SS
- `text` : transcription
- `model` : modèle Whisper utilisé
- `source` : `voice_dictation` ou `voice_dictation_gui`

## 6. Configuration & Déploiement

### 6.1 Dépendances système

```bash
sudo apt install -y \
    xdotool \
    xclip \
    portaudio19-dev \
    libnotify-bin \
    python3-pyaudio \
    gnome-terminal
```

### 6.2 Dépendances Python

```bash
pip install pyaudio requests pynput sounddevice numpy
```

**Fichier requirements.txt** : contient uniquement `pynput` (les autres sont assumées installées)

### 6.3 Configuration par fichier

**Constantes modifiables** (dans chaque fichier .py) :

| Constante | Description | Valeur défaut |
|-----------|-------------|---------------|
| `WHISPER_API` | URL API Whisper | `http://localhost:9001/v1/audio/transcriptions` |
| `WHISPER_MODEL` | Modèle par défaut | `Systran/faster-whisper-base` |
| `SAMPLE_RATE` | Fréquence audio | 16000 Hz |
| `CHANNELS` | Canaux audio | 1 (mono) |
| `AUDIO_DEVICE` | Index device PyAudio | 4 (C270) ou None (défaut) |
| `AUTO_SEND` | Envoi auto Claude | False (mode 1 uniquement) |
| `SHOW_NOTIFICATIONS` | Notifs desktop | True (mode 1 uniquement) |
| `LOG_FILE` | Fichier log | `/data/projects/infrastructure/logs/...` |

### 6.4 Démarrage des modes

**Mode 1 (Claude Voice Input)** :
```bash
/data/projects/PRJ-023-voice-dictation/20_scripts/start_claude_voice_input.sh
```
Ouvre un terminal graphique avec logs visibles.

**Mode 2 (CLI Hotkeys)** :
```bash
python3 /data/projects/PRJ-023-voice-dictation/voice_dictation.py
```

**Mode 3 (GUI)** :
```bash
python3 /data/projects/PRJ-023-voice-dictation/voice_dictation_gui.py
```

### 6.5 Autostart Claude Voice Input

Le mode 1 est configuré pour se lancer automatiquement au démarrage de la session Linux.

**Activation** : déjà actif par défaut (desktop entry créé)

**Vérification** :
```bash
ls -l ~/.config/autostart/claude-voice-input.desktop
```

**Modification** : éditer le fichier desktop entry ou utiliser `manage_voice_input_autostart.sh`

### 6.6 Prérequis infrastructure

**Container Whisper GPU** : doit être démarré avant utilisation.

**Vérification** :
```bash
docker ps | grep whisper
curl -s http://localhost:9001/health
```

**Démarrage** :
```bash
docker start whisper
```

## 7. Exigences Non-Fonctionnelles

### 7.1 Performance

- **Latence transcription** : <3s pour 10s de parole (modèle base, GTX 1080)
- **Modèle large-v3** : ~10-15s pour 10s de parole (plus précis, plus lent)
- **Chargement modèle** : ~1s (base) / ~40s (large-v3)
- **Démarrage app** : <2s (vérification Whisper incluse)

### 7.2 Robustesse

- **Vérification Whisper** : check au démarrage, notification si indisponible
- **Gestion erreurs audio** : messages clairs si device inaccessible
- **Timeout** : 60s sur requêtes Whisper
- **Logs** : création automatique répertoires manquants
- **Process unique** : détection + kill instance existante avant relance (mode 1)

### 7.3 Utilisabilité

- **Feedback visuel** : couleurs terminal (modes 1 et 2), status bar (mode 3)
- **Feedback audio** : beep au début d'enregistrement (mode 1)
- **Notifications** : desktop notify-send (mode 1)
- **Raccourcis clavier** : documentés, intuitifs (F9/F10, Ctrl+Space, Space)
- **Raccourcis mode GUI** : Space (toggle), Echap (quit)

### 7.4 Maintenabilité

- **Code modulaire** : chaque mode dans un fichier distinct
- **Configuration centralisée** : constantes en haut de chaque fichier
- **Logs structurés** : format JSON Lines pour parsing facile
- **Documentation** : README.md complet, docstrings Python
- **Scripts de lancement** : automatisation démarrage + autostart

### 7.5 Sécurité

- **API locale uniquement** : Whisper sur localhost (pas d'envoi données externes)
- **Pas de stockage audio** : fichiers WAV temporaires supprimés après transcription
- **Logs texte** : uniquement transcriptions, pas d'audio enregistré
- **Permissions** : lecture micro nécessaire, aucune élévation de privilèges

### 7.6 Compatibilité

- **OS** : Ubuntu 22.04 LTS (testé), Linux X11 (requis pour xdotool)
- **Desktop** : GNOME (gnome-terminal), adaptable autres DE
- **Python** : 3.10+ (utilise stdlib récente)
- **GPU** : GTX 1080 (Compute 6.1), modèles Whisper optimisés

### 7.7 Limites connues

- **X11 requis** : xdotool et xclip ne fonctionnent pas sur Wayland natif
- **Device audio hardcodé** : nécessite modification code pour changer (sauf GUI)
- **Mono uniquement** : pas de support stéréo (Whisper ne l'utilise pas)
- **Pas de VAD** : détection voix manuelle (hotkeys), pas de détection automatique
- **Timeout API** : transcriptions >60s sont coupées

---

**Dernière mise à jour** : 2026-03-18
**Auteur** : Claude Code (exploration automatique)
**Basé sur** : README.md, code source (1197 lignes Python), scripts lanceurs
