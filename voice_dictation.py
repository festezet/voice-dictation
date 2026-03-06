#!/usr/bin/env python3
"""
Voice Dictation - Transcription temps réel avec Whisper GPU
Utilise le serveur Whisper existant (localhost:9001)

Raccourcis:
  - F9 : Démarrer/Arrêter l'enregistrement
  - F10 : Quitter proprement
  - Echap : Quitter

Le texte transcrit est automatiquement tapé à la position du curseur
et copié dans le presse-papier.
Les transcriptions sont sauvegardées dans un fichier log.
"""

import pyaudio
import wave
import requests
import subprocess
import tempfile
import os
import threading
import time
import signal
import sys
import json
from datetime import datetime

# Configuration
WHISPER_API = "http://localhost:9001/v1/audio/transcriptions"
# Modèle rapide pour dictée temps réel (base = ~1s de chargement vs large = ~40s)
WHISPER_MODEL = "Systran/faster-whisper-base"
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK = 1024
FORMAT = pyaudio.paInt16
# Périphérique audio (None = défaut, ou index: 4=webcam, 6=carte son)
AUDIO_DEVICE = 4  # C270 HD WEBCAM

# Fichier de log des transcriptions (format JSON pour intégration BDD)
TRANSCRIPTIONS_LOG = "/data/projects/infrastructure/logs/voice_transcriptions.jsonl"

# Couleurs terminal
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'

class VoiceDictation:
    def __init__(self):
        self.recording = False
        self.running = True
        self.audio = pyaudio.PyAudio()
        self.frames = []
        self.stream = None
        self.hotkey_thread = None
        self.last_transcription = None

        # Créer le dossier logs si nécessaire
        log_dir = os.path.dirname(TRANSCRIPTIONS_LOG)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

    def print_status(self, message, color=RESET):
        print(f"{color}{message}{RESET}")

    def copy_to_clipboard(self, text):
        """Copie le texte dans le presse-papier"""
        try:
            # Essayer xclip d'abord (X11)
            process = subprocess.Popen(['xclip', '-selection', 'clipboard'],
                                      stdin=subprocess.PIPE)
            process.communicate(text.encode('utf-8'))
            return True
        except FileNotFoundError:
            try:
                # Essayer xsel comme alternative
                process = subprocess.Popen(['xsel', '--clipboard', '--input'],
                                          stdin=subprocess.PIPE)
                process.communicate(text.encode('utf-8'))
                return True
            except FileNotFoundError:
                self.print_status("  (xclip/xsel non installé - presse-papier désactivé)", YELLOW)
                return False

    def save_transcription(self, text):
        """Sauvegarde la transcription dans le fichier log JSON"""
        try:
            entry = {
                "timestamp": datetime.now().isoformat(),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": datetime.now().strftime("%H:%M:%S"),
                "text": text,
                "model": WHISPER_MODEL,
                "source": "voice_dictation"
            }

            with open(TRANSCRIPTIONS_LOG, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')

            return True
        except Exception as e:
            self.print_status(f"  Erreur sauvegarde log: {e}", YELLOW)
            return False

    def list_audio_devices(self):
        """Liste les périphériques audio disponibles"""
        print(f"\n{BLUE}=== Périphériques audio ==={RESET}")
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                print(f"  [{i}] {info['name']}")
        print(f"""
{YELLOW}Exemple :{RESET}
  # Utiliser la webcam (index 4)
  python3 voice_dictation.py --device 4

  # Utiliser la carte son (index 6)
  python3 voice_dictation.py --device 6
""")

    def start_recording(self, device_index=None):
        """Démarre l'enregistrement audio"""
        if self.recording:
            return

        self.frames = []
        self.recording = True

        # Utiliser le périphérique spécifié ou le défaut
        dev_idx = device_index if device_index is not None else AUDIO_DEVICE

        try:
            open_params = {
                'format': FORMAT,
                'channels': CHANNELS,
                'rate': SAMPLE_RATE,
                'input': True,
                'frames_per_buffer': CHUNK
            }
            if dev_idx is not None:
                open_params['input_device_index'] = dev_idx

            self.stream = self.audio.open(**open_params)
            self.print_status("  Enregistrement en cours... (F9 pour arrêter)", RED)

            # Thread d'enregistrement
            self.record_thread = threading.Thread(target=self._record_audio)
            self.record_thread.start()

        except Exception as e:
            self.print_status(f"Erreur ouverture micro: {e}", RED)
            self.recording = False

    def _record_audio(self):
        """Thread d'enregistrement audio"""
        while self.recording and self.running:
            try:
                data = self.stream.read(CHUNK, exception_on_overflow=False)
                self.frames.append(data)
            except Exception as e:
                break

    def stop_recording(self):
        """Arrête l'enregistrement et transcrit"""
        if not self.recording:
            return

        self.recording = False

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None

        if hasattr(self, 'record_thread'):
            self.record_thread.join(timeout=1)

        if not self.frames:
            self.print_status("  Aucun audio enregistré", YELLOW)
            return

        self.print_status("  Transcription en cours...", BLUE)

        # Sauvegarder en WAV temporaire
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as f:
            temp_path = f.name

        try:
            wf = wave.open(temp_path, 'wb')
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(self.audio.get_sample_size(FORMAT))
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b''.join(self.frames))
            wf.close()

            # Envoyer à Whisper API
            text = self.transcribe(temp_path)

            if text:
                self.print_status(f"  Texte: {text}", GREEN)
                self.last_transcription = text
                # Copier dans presse-papier et sauvegarder (pas de type_text, utiliser coller manuellement)
                self.copy_to_clipboard(text)
                self.save_transcription(text)
            else:
                self.print_status("  Aucun texte détecté", YELLOW)

        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

    def transcribe(self, audio_path):
        """Envoie l'audio au serveur Whisper"""
        try:
            with open(audio_path, 'rb') as f:
                files = {'file': ('audio.wav', f, 'audio/wav')}
                data = {
                    'model': WHISPER_MODEL,
                    'language': 'fr',  # Français par défaut
                    'response_format': 'json'
                }

                response = requests.post(WHISPER_API, files=files, data=data, timeout=120)

                if response.status_code == 200:
                    result = response.json()
                    return result.get('text', '').strip()
                else:
                    self.print_status(f"  Erreur API: {response.status_code}", RED)
                    return None

        except requests.exceptions.ConnectionError:
            self.print_status("  Erreur: Serveur Whisper non accessible (localhost:9001)", RED)
            return None
        except Exception as e:
            self.print_status(f"  Erreur transcription: {e}", RED)
            return None

    def type_text(self, text):
        """Tape le texte à la position du curseur avec xdotool"""
        # Ne pas taper si l'application est en train de se fermer
        if not self.running:
            return

        try:
            # Petit délai pour laisser le focus revenir à la fenêtre
            time.sleep(0.1)
            # Vérifier à nouveau après le délai
            if not self.running:
                return
            subprocess.run(['xdotool', 'type', '--clearmodifiers', text], check=True)
        except subprocess.CalledProcessError as e:
            self.print_status(f"  Erreur xdotool: {e}", RED)
        except FileNotFoundError:
            self.print_status("  Erreur: xdotool non installé", RED)

    def toggle_recording(self):
        """Bascule l'état d'enregistrement"""
        if self.recording:
            self.stop_recording()
        else:
            self.start_recording()

    def run_with_keyboard(self):
        """Mode avec raccourcis clavier (nécessite pynput)"""
        try:
            from pynput import keyboard
        except ImportError:
            self.print_status("Installation de pynput...", YELLOW)
            subprocess.run([sys.executable, '-m', 'pip', 'install', 'pynput', '-q'])
            from pynput import keyboard

        def on_press(key):
            try:
                if key == keyboard.Key.f9:
                    self.toggle_recording()
                    return True  # Consommer l'événement
                elif key == keyboard.Key.f10:
                    self.print_status("\n  F10 pressé - Fermeture...", YELLOW)
                    self.running = False
                    return False
                elif key == keyboard.Key.esc:
                    self.running = False
                    return False
            except AttributeError:
                pass
            return True

        print(f"""
{GREEN}╔══════════════════════════════════════════════════════════╗
║           VOICE DICTATION - Whisper GPU                   ║
╠══════════════════════════════════════════════════════════╣
║  F9     : Démarrer/Arrêter l'enregistrement              ║
║  F10    : Quitter proprement                              ║
║  Ctrl+V : Coller la transcription                        ║
╠══════════════════════════════════════════════════════════╣
║  Serveur: {WHISPER_API:<37}   ║
║  Langue : Français                                        ║
╚══════════════════════════════════════════════════════════╝{RESET}
""")

        # Vérifier connexion Whisper
        try:
            r = requests.get("http://localhost:9001/health", timeout=2)
            self.print_status("Serveur Whisper: OK", GREEN)
        except:
            self.print_status("Serveur Whisper: NON ACCESSIBLE", RED)
            self.print_status("Assurez-vous que le container whisper est démarré", YELLOW)

        self.list_audio_devices()
        self.print_status("En attente... Appuyez sur F9 pour parler\n", BLUE)

        with keyboard.Listener(on_press=on_press) as listener:
            while self.running:
                time.sleep(0.1)
            listener.stop()

    def run_simple(self):
        """Mode simple avec Entrée pour enregistrer"""
        print(f"""
{GREEN}╔══════════════════════════════════════════════════════════╗
║           VOICE DICTATION - Whisper GPU                   ║
╠══════════════════════════════════════════════════════════╣
║  Entrée : Démarrer l'enregistrement                      ║
║  Entrée : Arrêter et transcrire                          ║
║  q      : Quitter                                         ║
╚══════════════════════════════════════════════════════════╝{RESET}
""")

        while self.running:
            try:
                cmd = input(f"{BLUE}[Entrée=Enregistrer, q=Quitter]{RESET} ")
                if cmd.lower() == 'q':
                    break

                self.start_recording()
                input(f"{RED}[Entrée=Arrêter]{RESET} ")
                self.stop_recording()
                print()

            except KeyboardInterrupt:
                break

    def cleanup(self):
        """Nettoie les ressources"""
        self.running = False
        self.recording = False
        if self.stream:
            self.stream.close()
        self.audio.terminate()
        print(f"\n{GREEN}Au revoir!{RESET}")


def main():
    global AUDIO_DEVICE, WHISPER_MODEL

    import argparse
    parser = argparse.ArgumentParser(description='Voice Dictation avec Whisper GPU')
    parser.add_argument('--simple', action='store_true', help='Mode simple (sans hotkey global)')
    parser.add_argument('--lang', default='fr', help='Langue (fr, en, etc.)')
    parser.add_argument('--device', type=int, help='Index périphérique audio (ex: 4=webcam, 6=carte son)')
    parser.add_argument('--large', action='store_true', help='Utiliser le modèle large (plus lent mais précis)')
    args = parser.parse_args()

    if args.device is not None:
        AUDIO_DEVICE = args.device
    if args.large:
        WHISPER_MODEL = "Systran/faster-whisper-large-v3"

    dictation = VoiceDictation()

    def signal_handler(sig, frame):
        dictation.cleanup()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)

    try:
        if args.simple:
            dictation.run_simple()
        else:
            dictation.run_with_keyboard()
    finally:
        dictation.cleanup()


if __name__ == '__main__':
    main()
