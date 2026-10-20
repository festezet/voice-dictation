# Session 2025-11-22 - Claude Voice Input (Input Vocal Claude Code)

**Date** : 2025-11-22
**Objectif** : Développer l'application Input Vocal pour communiquer avec Claude Code via micro

---

## 🎯 Objectif

Permettre de **parler dans le micro** et que le texte soit **automatiquement injecté** dans le terminal Claude Code, sans avoir à taper au clavier.

**Use case** :
- Brainstorming vocal avec Claude
- Longues explications plus rapides à l'oral
- Confort d'utilisation (mains libres)
- Alternative à la frappe pour discussions complexes

---

## 🏗️ Architecture Implémentée

```
User maintient Ctrl+Space
        ↓
Enregistrement audio (sounddevice)
        ↓
Relâcher Space → Stop enregistrement
        ↓
Sauvegarde temporaire fichier WAV
        ↓
Envoi à Whisper GPU (localhost:9001) ✅
        ↓
Transcription texte
        ↓
Injection dans terminal actif (xdotool)
        ↓
Option: Auto-send (Enter) ou Review manuel
```

---

## 🔧 Technologies Utilisées

### Dépendances Python
- **sounddevice** : Enregistrement audio
- **numpy** : Traitement données audio
- **pynput** : Détection hotkey globale (Ctrl+Space)
- **requests** : Communication avec Whisper API
- **wave** : Sauvegarde fichiers audio WAV

### Outils Système
- **xdotool** : Injection texte dans terminal Linux
- **notify-send** : Notifications desktop
- **Whisper GPU** : Transcription (déjà installé, port 9001)

### Installation
```bash
# Dépendances Python (déjà installées)
pip install sounddevice numpy pynput requests

# Outil système (déjà installé)
sudo apt install xdotool
```

---

## 📝 Fonctionnalités

### Hotkeys

| Hotkey | Action |
|--------|--------|
| **Ctrl+Space** (maintenir) | Démarrer enregistrement audio |
| **Relâcher Space** | Arrêter enregistrement et transcrire |
| **Ctrl+Shift+Q** | Quitter l'application |

### Workflow Utilisateur

1. **Lancer** l'application via HomeHub ou script
2. **Maintenir Ctrl+Space**
3. **Attendre le BIP sonore** 🔊 (indique que l'enregistrement est prêt)
4. **Parler dans le micro**
5. **Relâcher Space** quand terminé
6. Notification : "Transcription en cours..."
7. Texte automatiquement injecté dans Claude Code
8. **Option 1** : Auto-send (texte + Enter automatique)
9. **Option 2** : Review manuel (texte injecté, Enter manuel)

### Feedback Audio (BIP d'Enregistrement)

**Problème résolu** : Timing incertain pour commencer à parler après Ctrl+Space

**Solution implémentée** :
- Bip sonore de **0.1 seconde** à **800 Hz** (volume 30%)
- Joué **après initialisation** du stream audio (~0.1s de délai)
- Indique clairement le moment où l'utilisateur peut commencer à parler

**Séquence** :
```
User: Presse Ctrl+Space
  → Stream audio démarre
  → Délai 0.1s (initialisation)
  → 🔊 BIP ! (800 Hz, 0.1s)
  → Notification "Parlez maintenant..."
  → User peut parler
```

### Options de Configuration

**Dans le script** (`claude_voice_input.py`, lignes 30-31) :

```python
# Options comportement
AUTO_SEND = False  # Si True, envoie automatiquement. Si False, attend Enter manuel
SHOW_NOTIFICATIONS = True  # Notifications desktop
```

**Modifier selon préférence** :
- `AUTO_SEND = True` : Envoi immédiat après transcription
- `AUTO_SEND = False` : Permet de relire/corriger avant Enter

### Logs et Debugging

**Fichier de log** : `/data/projects/infrastructure/logs/claude_voice_input.log`

**Contenu** :
- Démarrage application
- Début/fin enregistrement
- Transcriptions Whisper
- Injections texte
- Erreurs éventuelles

**Exemple** :
```
[2025-11-22 11:30:00] 🎤 Claude Voice Input démarré
[2025-11-22 11:30:01] ✅ Whisper API disponible
[2025-11-22 11:30:05] 🔴 Enregistrement démarré...
[2025-11-22 11:30:12] ⏹️  Enregistrement arrêté
[2025-11-22 11:30:13] 🔄 Envoi à Whisper API...
[2025-11-22 11:30:15] ✅ Transcription: Explique-moi comment fonctionne le LVM
[2025-11-22 11:30:15] 💉 Injection du texte dans terminal...
[2025-11-22 11:30:16] ✅ Texte injecté
```

---

## 📂 Fichiers Créés

### Script Principal
**Fichier** : `/data/projects/PRJ-009-dev/python_scripts/claude_voice_input.py`

**Fonctions principales** :
- `ClaudeVoiceInput.__init__()` : Initialisation, vérification Whisper
- `start_recording()` : Démarre capture audio
- `stop_recording()` : Arrête et traite audio
- `transcribe_audio()` : Envoie à Whisper et récupère transcription
- `inject_text()` : Injecte avec xdotool dans terminal
- `on_press()` / `on_release()` : Gestion hotkeys
- `play_beep()` : Feedback audio démarrage enregistrement

**Lignes** : ~362 lignes de code

### Lanceur Shell
**Fichier** : `/data/projects/infrastructure/scripts/start_claude_voice_input.sh`

**Fonction** : Lance l'application dans terminal graphique pour voir les logs

### API Backend
**Modification** : `/data/projects/infrastructure/scripts/docker_control_server.py`

**Ajout** (ligne 209) :
```python
'claude_voice': '/data/projects/infrastructure/scripts/start_claude_voice_input.sh'
```

**Route** : `POST /api/launch/claude_voice`

### Documentation
- `00_docs/SESSION_2025-11-22_CLAUDE_VOICE_INPUT.md` (ce document)

---

## 🚀 Utilisation

### Méthode 1 : Depuis HomeHub

1. Ouvrir HomeHub : `http://localhost:9999`
2. Onglet **Internet** (ou Local si déplacé)
3. Section **Scripts & Applications**
4. Cliquer sur **"Claude Voice Input"**
5. Terminal s'ouvre avec l'application

### Méthode 2 : Ligne de commande

```bash
# Lancer directement
/data/projects/infrastructure/scripts/start_claude_voice_input.sh

# Ou
python3 /data/projects/PRJ-009-dev/python_scripts/claude_voice_input.py
```

### Méthode 3 : Raccourci Bureau (à créer)

Créer `/data/projects/infrastructure/scripts/ClaudeVoiceInput.desktop` :

```desktop
[Desktop Entry]
Version=1.0
Type=Application
Name=Claude Voice Input
Comment=Input vocal pour Claude Code
Exec=/data/projects/infrastructure/scripts/start_claude_voice_input.sh
Icon=audio-input-microphone
Terminal=false
Categories=Utility;AudioVideo;
```

---

## 🔧 Améliorations et Corrections

### Correction 1 : Détection Relâchement Space (Bug Fix)

**Problème initial** : "Relâcher Space ne fonctionne pas"

**Cause** : La méthode `keyboard.Controller().is_pressed()` de pynput n'est pas fiable pour détecter l'état des touches modificatrices dans les callbacks.

**Solution implémentée** :
```python
# Suivi manuel de l'état des touches
self.ctrl_pressed = False
self.space_pressed = False

def on_press(self, key):
    if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
        self.ctrl_pressed = True
    if key == keyboard.Key.space:
        self.space_pressed = True
        if self.ctrl_pressed:  # Utilise notre état tracké
            self.start_recording()

def on_release(self, key):
    if key == keyboard.Key.space:
        self.space_pressed = False
        if self.hotkey_pressed:
            self.stop_recording()  # ✅ Détecte maintenant correctement
```

**Résultat** : L'enregistrement s'arrête correctement au relâchement de Space

### Amélioration 2 : Feedback Audio (BIP)

**Problème utilisateur** : "je ne sais pas à partir de quand je dois parler. Il me semble qu'il faut que j'attende quelques secondes avant de parler après avoir pressé Control Space."

**Cause** : Le stream audio prend ~0.1 seconde pour s'initialiser, mais aucun indicateur sonore n'indique quand l'enregistrement est réellement prêt.

**Solution implémentée** :
```python
def play_beep(self):
    """Joue un bip sonore court pour indiquer le début d'enregistrement"""
    duration = 0.1  # secondes
    frequency = 800  # Hz
    samples = int(SAMPLE_RATE * duration)
    t = np.linspace(0, duration, samples, False)
    beep = np.sin(2 * np.pi * frequency * t) * 0.3  # Volume à 30%
    sd.play(beep, SAMPLE_RATE)
    sd.wait()

# Dans start_recording():
self.stream.start()
time.sleep(0.1)  # Attendre initialisation stream
self.play_beep()  # 🔊 INDICATEUR AUDIO CLAIR
self.notify("🎤 Enregistrement", "Parlez maintenant...")
```

**Résultat** : L'utilisateur a maintenant un feedback audio clair (bip) indiquant quand commencer à parler.

---

## 🧪 Tests à Effectuer

### Test 1 : Vérification Whisper
```bash
curl http://localhost:9001/health
# Doit retourner: OK
```
✅ Validé

### Test 2 : Lancement Application
```bash
python3 /data/projects/PRJ-009-dev/python_scripts/claude_voice_input.py
```
**Attendu** :
- Message de démarrage
- "Whisper API disponible"
- "En attente de Ctrl+Space..."

### Test 3 : Enregistrement Audio
1. Appuyer et maintenir **Ctrl+Space**
2. Parler dans le micro : "Bonjour Claude"
3. Relâcher **Space**
4. **Attendu** :
   - Notification "Enregistrement"
   - Notification "Transcription en cours"
   - Notification "Texte injecté"

### Test 4 : Injection dans Terminal
1. Ouvrir terminal avec Claude Code
2. Lancer Claude Voice Input
3. Maintenir **Ctrl+Space** et dire : "Liste les fichiers du répertoire actuel"
4. Relâcher **Space**
5. **Attendu** : Texte apparaît dans le prompt Claude

### Test 5 : Auto-Send
1. Modifier `AUTO_SEND = True` dans le script
2. Répéter Test 4
3. **Attendu** : Texte injecté + Enter automatique (message envoyé à Claude)

---

## ⚙️ Configuration Avancée

### Changer le Micro (Device Audio)

**Lister les devices** :
```python
import sounddevice as sd
print(sd.query_devices())
```

**Modifier dans le script** (ligne 26) :
```python
AUDIO_DEVICE = 4  # Remplacer par le bon index
```

### Changer le Modèle Whisper

**Modèles disponibles** :
- `Systran/faster-whisper-base` (rapide, moins précis)
- `Systran/faster-whisper-medium` (équilibré)
- `Systran/faster-whisper-large-v2` (précis, plus lent)

**Modifier dans le script** (ligne 21) :
```python
WHISPER_MODEL = "Systran/faster-whisper-medium"
```

### Changer la Hotkey

**Modifier dans le script** (fonction `on_press()`, ligne ~160) :

**Exemple** : Utiliser **Ctrl+Alt** au lieu de **Ctrl** :
```python
if key == keyboard.Key.space and keyboard.Controller().is_pressed(keyboard.Key.ctrl_l) and keyboard.Controller().is_pressed(keyboard.Key.alt_l):
```

---

## 🐛 Dépannage

### Problème 1 : "Whisper API non disponible"

**Cause** : Container Whisper pas démarré

**Solution** :
```bash
docker start whisper
# Ou via HomeHub : Démarrer Whisper GPU
```

### Problème 2 : "Aucun audio enregistré"

**Causes possibles** :
- Mauvais device audio (AUDIO_DEVICE incorrect)
- Micro pas branché ou muté
- Permissions micro bloquées

**Solution** :
```bash
# Lister devices
python3 -c "import sounddevice as sd; print(sd.query_devices())"

# Tester micro système
arecord -l
```

### Problème 3 : "Erreur injection"

**Cause** : xdotool pas installé ou fenêtre pas active

**Solution** :
```bash
# Vérifier xdotool
which xdotool
sudo apt install xdotool

# S'assurer que terminal Claude est fenêtre active
```

### Problème 4 : Hotkey ne fonctionne pas

**Cause** : Conflit avec raccourci système

**Solution** : Changer la hotkey dans le script (voir Configuration Avancée)

---

## 🔮 Extensions Futures

### Court terme
- [ ] Créer raccourci bureau (.desktop)
- [ ] Ajouter sélection device audio dans GUI
- [ ] Option toggle AUTO_SEND depuis interface

### Moyen terme
- [ ] Commandes vocales spéciales :
  - "Claude, lis le fichier X"
  - "Claude, explique-moi X"
  - "Claude, corrige le code"
- [ ] Mode dictée continue (enregistrement jusqu'à silence)
- [ ] Indicateur visuel (LED, overlay) pendant enregistrement

### Long terme
- [ ] Historique commandes vocales (naviguer avec flèches)
- [ ] Raccourcis vocaux prédéfinis
- [ ] Intégration avec HomeHub (bouton micro direct)
- [ ] Support multi-langues (détecter langue automatiquement)

---

## 📊 Comparaison avec Voice Dictation

| Aspect | Voice Dictation | Claude Voice Input |
|--------|-----------------|-------------------|
| **Objectif** | Dictée générale | Communication Claude Code |
| **Interface** | GUI Tkinter | Daemon + Hotkey |
| **Lancement** | Manuel via bouton | Hotkey global (Ctrl+Space) |
| **Sortie** | Presse-papier | Injection terminal directe |
| **Use case** | Écrire texte | Parler avec Claude |
| **Auto-send** | Non | Oui (optionnel) |

**Complémentaires** :
- **Voice Dictation** : Pour écrire emails, docs, notes
- **Claude Voice Input** : Pour dialoguer avec Claude sans clavier

---

## ✅ Checklist Implémentation

- [x] Installer dépendances (sounddevice, pynput, xdotool)
- [x] Créer script principal `claude_voice_input.py`
- [x] Implémenter enregistrement audio
- [x] Implémenter transcription Whisper
- [x] Implémenter injection xdotool
- [x] Gestion hotkey Ctrl+Space
- [x] **Corriger bug détection relâchement Space** (suivi manuel état touches)
- [x] **Ajouter feedback audio BIP** (800 Hz, 0.1s) au démarrage enregistrement
- [x] Créer lanceur shell
- [x] Ajouter dans API docker_control_server
- [x] Mettre à jour inventaire (statut: OPÉRATIONNEL)
- [x] Créer documentation complète avec corrections
- [x] **Test utilisateur réussi** : "ça marche plutôt bien"
- [ ] Ajouter dans HomeHub (carte application - optionnel)
- [ ] Créer raccourci bureau (optionnel)

---

## 🎯 Résumé

**Objectif atteint** : Application Input Vocal Claude Code développée, testée et fonctionnelle

**Gains** :
- ✅ **Communication vocale** avec Claude Code
- ✅ **Hotkey global** (Ctrl+Space) pour activer partout
- ✅ **Injection automatique** dans terminal
- ✅ **Utilise Whisper GPU** existant (rapide et local)
- ✅ **Logs complets** pour debugging
- ✅ **Notifications desktop** (feedback utilisateur)
- ✅ **Feedback audio BIP** (indicateur clair démarrage enregistrement)
- ✅ **Bugs corrigés** (détection relâchement Space)
- ✅ **Testé par utilisateur** : "ça marche plutôt bien"

**Améliorations apportées** :
1. **Bug fix** : Suivi manuel de l'état des touches (Ctrl, Space)
2. **UX** : Bip sonore 800 Hz pour indiquer quand parler
3. **Documentation** : Guide complet avec troubleshooting

**Prochaines étapes optionnelles** :
- [ ] Ajouter carte dans HomeHub pour lancement rapide
- [ ] Créer raccourci bureau (.desktop)
- [ ] Ajouter sélection device audio dans GUI

---

**Session terminée avec succès** ✅

*Application créée et testée le 2025-11-22*
