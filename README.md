# Voice Dictation (PRJ-023)

## 🎯 Objectif

Système complet de dictée vocale avec **Whisper GPU** offrant plusieurs modes d'utilisation :
- **claude_voice_input.py** : Input vocal pour Claude Code (terminal graphique, autostart)
- **voice_dictation_gui.py** : Interface GUI Tkinter avec boutons et logs visuels
- **voice_dictation.py** : Version CLI avec hotkeys globaux (F9=record, F10=quit)

Utilise le serveur Whisper GPU existant sur **localhost:9001** pour transcription ultra-rapide.

## 📂 Structure

```
voice-dictation/
├── claude_voice_input.py           # Input vocal Claude Code (12K)
├── voice_dictation_gui.py          # Interface GUI Tkinter (17K)
├── voice_dictation.py              # CLI avec hotkeys (15K)
├── 20_scripts/
│   ├── start_claude_voice_input.sh       # Lanceur Claude input (autostart)
│   ├── start_voice_dictation.sh          # Lanceur voice dictation
│   └── manage_voice_input_autostart.sh   # Gestion autostart/systemd
├── 30_data/                           # Logs transcriptions
├── 00_docs/
└── tests/
```

## 🚀 Démarrage Rapide

### Mode 1 : Claude Voice Input (Recommandé pour Claude Code)

**Démarrage automatique au login Linux** :
```bash
# Activé par défaut (voir autostart ci-dessous)
# Lance automatiquement au démarrage de la session
```

**Lancement manuel** :
```bash
/data/projects/PRJ-023-voice-dictation/20_scripts/start_claude_voice_input.sh
```

### Mode 2 : GUI Tkinter

```bash
python3 /data/projects/PRJ-023-voice-dictation/voice_dictation_gui.py
```

**Fonctionnalités GUI** :
- Boutons Start/Stop Recording
- Logs transcriptions en temps réel
- Historique sauvegardé
- Copie automatique dans presse-papier

### Mode 3 : CLI avec Hotkeys

```bash
python3 /data/projects/PRJ-023-voice-dictation/voice_dictation.py
```

**Raccourcis** :
- **F9** : Démarrer/Arrêter enregistrement
- **F10** : Quitter proprement
- **Echap** : Quitter

Le texte transcrit est automatiquement :
- ✅ Tapé à la position du curseur
- ✅ Copié dans le presse-papier
- ✅ Sauvegardé dans un fichier log

## ⚙️ Configuration Démarrage Automatique

### Gérer l'Autostart

```bash
# Vérifier l'état
/data/projects/PRJ-023-voice-dictation/20_scripts/manage_voice_input_autostart.sh status

# Activer démarrage automatique
/data/projects/PRJ-023-voice-dictation/20_scripts/manage_voice_input_autostart.sh enable

# Désactiver démarrage automatique
/data/projects/PRJ-023-voice-dictation/20_scripts/manage_voice_input_autostart.sh disable
```

### Fichiers Autostart

**Desktop Entry** : `~/.config/autostart/claude-voice-input.desktop`
- Lance `start_claude_voice_input.sh` au login
- Status : **Activé par défaut**
- Chemin actuel : `/data/projects/PRJ-023-voice-dictation/20_scripts/start_claude_voice_input.sh`

**Alternative Systemd** : `~/.config/systemd/user/claude-voice-input.service`
- Service utilisateur systemd (optionnel)
- Géré via `manage_voice_input_autostart.sh enable-systemd`

## 🔧 Technologies

- **Backend** : Python 3
- **Transcription** : Whisper GPU (API localhost:9001)
- **Audio** : PyAudio, wave
- **GUI** : Tkinter
- **Hotkeys** : pynput (CLI mode)
- **Clipboard** : subprocess (xdotool, xclip)

## 📝 Dépendances

```bash
pip install pyaudio requests pynput
```

**Packages système requis** :
```bash
sudo apt install xdotool xclip portaudio19-dev
```

## 📊 Status

- **Catégorie** : development
- **Status** : active
- **Dernière mise à jour** : 2025-12-03
- **ID Unique** : PRJ-023

## 🎤 Utilisation Typique

### Workflow Claude Code

1. **Au démarrage Linux** → Claude Voice Input se lance automatiquement
2. **Pendant coding** → Parler dans le micro
3. **Transcription** → Texte apparaît dans terminal Claude Code
4. **Copie auto** → Texte dans presse-papier (Ctrl+V)

### Workflow Général (GUI)

1. Lancer GUI : `python3 voice_dictation_gui.py`
2. Cliquer "Start Recording"
3. Parler
4. Cliquer "Stop Recording"
5. Texte transcrit apparaît et est copié

### Workflow Hotkeys (CLI)

1. Lancer : `python3 voice_dictation.py`
2. Appuyer **F9** pour enregistrer
3. Parler
4. Appuyer **F9** pour arrêter
5. Texte transcrit tapé automatiquement à position curseur

## 🔗 Documentation

- **Serveur Whisper** : Container Docker sur port 9001 (infrastructure)
- **API Whisper** : `http://localhost:9001/v1/audio/transcriptions`
- **Configuration Claude** : `.claude/CLAUDE.md`

## 🐛 Troubleshooting

### Voice Input ne se lance pas au démarrage

```bash
# Vérifier status
/data/projects/PRJ-023-voice-dictation/20_scripts/manage_voice_input_autostart.sh status

# Réactiver
/data/projects/PRJ-023-voice-dictation/20_scripts/manage_voice_input_autostart.sh enable
```

### Whisper API injoignable

```bash
# Vérifier container Whisper
docker ps | grep whisper

# Démarrer si nécessaire
docker start whisper
```

### Permissions micro

```bash
# Vérifier périphériques audio
arecord -l

# Tester enregistrement
arecord -d 3 test.wav && aplay test.wav
```

---

*Créé le 2025-12-03 (réorganisation depuis infrastructure/scripts/ et dev/python_scripts/)*
*Ancien emplacement : Multiples emplacements consolidés*
