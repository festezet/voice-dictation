#!/usr/bin/env python3
"""
Claude Voice Input - Input vocal pour Claude Code
Permet de communiquer avec Claude Code via micro au lieu du clavier

Architecture:
- Hotkey global: Ctrl+Space (maintenir pour enregistrer)
- Enregistrement audio via sounddevice
- Transcription via Whisper GPU (localhost:9001)
- Injection dans terminal Claude avec xdotool
- Option auto-send ou review avant envoi

Auteur: Claude + Fabrice
Date: 2025-11-22
"""

import sounddevice as sd
import numpy as np
import wave
import requests
import tempfile
import os
import subprocess
import threading
import time
from pynput import keyboard
from datetime import datetime
import json

# Configuration
WHISPER_API = "http://localhost:9001/v1/audio/transcriptions"
WHISPER_MODEL = "Systran/faster-whisper-base"  # base < small < medium < large-v3
SAMPLE_RATE = 16000
CHANNELS = 1
AUDIO_DEVICE = None  # None = utiliser périphérique par défaut du système
AUDIO_OUTPUT_DEVICE = 9  # 9 = pulse (sortie avec son pour le beep)
WHISPER_TIMEOUT = 60  # Timeout en secondes pour la transcription

# Options comportement
AUTO_SEND = False  # Si True, envoie automatiquement. Si False, attend Enter manuel
SHOW_NOTIFICATIONS = True  # Notifications desktop

# Fichier de log
LOG_FILE = "/data/projects/infrastructure/logs/claude_voice_input.log"

class ClaudeVoiceInput:
    def __init__(self):
        self.recording = False
        self.frames = []
        self.stream = None
        self.hotkey_pressed = False

        # Tracking de l'état des touches
        self.ctrl_pressed = False
        self.space_pressed = False

        # Créer dossier logs si nécessaire
        log_dir = os.path.dirname(LOG_FILE)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

        self.log("🎤 Claude Voice Input démarré")
        self.log(f"📡 Whisper API: {WHISPER_API}")
        self.log(f"⚙️  Auto-send: {AUTO_SEND}")

        # Vérifier que Whisper est disponible
        if not self.check_whisper():
            self.log("❌ ERREUR: Whisper API non disponible sur localhost:9001")
            self.notify("Erreur Claude Voice Input", "Whisper API non disponible")
            return

        self.log("✅ Whisper API disponible")
        self.notify("Claude Voice Input", "Appuyez sur Ctrl+Space pour parler")

    def log(self, message):
        """Log dans fichier et console"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_msg = f"[{timestamp}] {message}"
        print(log_msg)

        try:
            with open(LOG_FILE, 'a') as f:
                f.write(log_msg + '\n')
        except Exception as e:
            print(f"Erreur log: {e}")

    def notify(self, title, message):
        """Notification desktop"""
        if not SHOW_NOTIFICATIONS:
            return
        try:
            subprocess.run(['notify-send', title, message], check=False)
        except:
            pass

    def play_beep(self):
        """Joue un bip sonore court pour indiquer le début d'enregistrement"""
        try:
            # Utiliser paplay (plus simple et fiable que sounddevice pour le beep)
            # Son court pour indiquer le début d'enregistrement
            self.log("🔊 Lecture du beep...")
            subprocess.run(
                ['paplay', '/usr/share/sounds/freedesktop/stereo/complete.oga'],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                timeout=2
            )
            self.log("✅ Beep joué")
        except Exception as e:
            # Si le beep échoue, pas grave, on continue
            self.log(f"⚠️  Beep échoué: {e}")
            pass

    def check_whisper(self):
        """Vérifie que Whisper API est disponible"""
        try:
            response = requests.get("http://localhost:9001/health", timeout=2)
            return response.status_code == 200
        except:
            return False

    def start_recording(self):
        """Démarre l'enregistrement audio"""
        if self.recording:
            return

        self.log("🔴 Enregistrement démarré...")
        self.recording = True
        self.frames = []

        # Callback pour enregistrer l'audio
        def callback(indata, frames, time_info, status):
            if status:
                self.log(f"⚠️  Audio status: {status}")
            if self.recording:
                self.frames.append(indata.copy())

        try:
            self.stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=np.int16,
                callback=callback,
                device=AUDIO_DEVICE
            )
            self.stream.start()

            # Attendre que le stream soit vraiment prêt
            time.sleep(0.1)

            # BEEP sonore pour indiquer qu'on peut parler
            self.play_beep()

            # Notification APRÈS le beep
            self.notify("🎤 Enregistrement", "Parlez maintenant...")

        except Exception as e:
            self.log(f"❌ Erreur démarrage enregistrement: {e}")
            self.recording = False

    def stop_recording(self):
        """Arrête l'enregistrement et traite l'audio"""
        if not self.recording:
            return

        self.recording = False

        if self.stream:
            self.stream.stop()
            self.stream.close()

        if not self.frames:
            self.log("⚠️  Aucun audio enregistré")
            return

        self.log("⏹️  Enregistrement arrêté")
        self.notify("⏹️ Traitement", "Transcription en cours...")

        # Convertir frames en numpy array
        audio_data = np.concatenate(self.frames, axis=0)

        # Sauvegarder dans fichier temporaire WAV
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as tmp_file:
            tmp_filename = tmp_file.name

            with wave.open(tmp_filename, 'wb') as wf:
                wf.setnchannels(CHANNELS)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(SAMPLE_RATE)
                wf.writeframes(audio_data.tobytes())

        # Transcrire avec Whisper
        transcription = self.transcribe_audio(tmp_filename)

        # Supprimer fichier temporaire
        try:
            os.unlink(tmp_filename)
        except:
            pass

        if transcription:
            self.inject_text(transcription)

    def transcribe_audio(self, audio_file):
        """Transcrit l'audio avec Whisper API"""
        try:
            self.log("🔄 Envoi à Whisper API...")

            with open(audio_file, 'rb') as f:
                files = {
                    'file': ('audio.wav', f, 'audio/wav')
                }
                data = {
                    'model': WHISPER_MODEL,
                    'response_format': 'json'
                }

                response = requests.post(
                    WHISPER_API,
                    files=files,
                    data=data,
                    timeout=WHISPER_TIMEOUT
                )

            if response.status_code == 200:
                result = response.json()
                transcription = result.get('text', '').strip()

                if transcription:
                    self.log(f"✅ Transcription: {transcription}")
                    return transcription
                else:
                    self.log("⚠️  Transcription vide")
                    self.notify("⚠️ Aucun texte", "Rien n'a été détecté")
            else:
                self.log(f"❌ Erreur Whisper: {response.status_code}")
                self.notify("❌ Erreur", "Échec transcription Whisper")

        except Exception as e:
            self.log(f"❌ Exception transcription: {e}")
            self.notify("❌ Erreur", f"Exception: {str(e)[:50]}")

        return None

    def inject_text(self, text):
        """Injecte le texte dans le terminal Claude Code"""
        if not text:
            return

        try:
            self.log(f"💉 Injection du texte dans terminal...")

            # Attendre un petit moment pour laisser le temps de relâcher les touches
            time.sleep(0.2)

            # Injecter le texte avec xdotool dans la fenêtre active
            # xdotool type simule la frappe de chaque caractère
            subprocess.run(['xdotool', 'type', '--', text], check=True)

            self.log("✅ Texte injecté")

            if AUTO_SEND:
                # Attendre un peu puis envoyer Enter
                time.sleep(0.3)
                subprocess.run(['xdotool', 'key', 'Return'], check=True)
                self.log("📤 Message envoyé automatiquement")
                self.notify("✅ Envoyé", text[:50] + "..." if len(text) > 50 else text)
            else:
                self.notify("✅ Texte injecté", "Appuyez sur Enter pour envoyer")

        except Exception as e:
            self.log(f"❌ Erreur injection: {e}")
            self.notify("❌ Erreur injection", str(e)[:50])

    def on_press(self, key):
        """Callback quand une touche est pressée"""
        try:
            # Tracker les touches Ctrl
            if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                self.ctrl_pressed = True

            # Tracker Space
            if key == keyboard.Key.space:
                self.space_pressed = True

                # Démarrer enregistrement si Ctrl+Space
                if self.ctrl_pressed and not self.hotkey_pressed:
                    self.hotkey_pressed = True
                    self.start_recording()
        except AttributeError:
            pass

    def on_release(self, key):
        """Callback quand une touche est relâchée"""
        try:
            # Tracker release Ctrl
            if key in (keyboard.Key.ctrl_l, keyboard.Key.ctrl_r):
                self.ctrl_pressed = False

            # Tracker release Space
            if key == keyboard.Key.space:
                self.space_pressed = False

                # Arrêter enregistrement si on était en train d'enregistrer
                if self.hotkey_pressed:
                    self.hotkey_pressed = False
                    # Démarrer traitement dans thread séparé pour ne pas bloquer
                    threading.Thread(target=self.stop_recording, daemon=True).start()

            # Ctrl+Shift+Q pour quitter
            if key == keyboard.Key.q:
                if self.ctrl_pressed:
                    # Vérifier Shift manuellement
                    try:
                        from pynput.keyboard import Controller, Key
                        controller = Controller()
                        # Simple: si Q est pressé avec Ctrl, on quitte
                        self.log("👋 Arrêt de Claude Voice Input")
                        self.notify("Claude Voice Input", "Arrêt du service")
                        return False  # Arrêter le listener
                    except:
                        pass

        except AttributeError:
            pass

    def run(self):
        """Lance l'écoute des hotkeys"""
        self.log("🎧 En attente de Ctrl+Space...")
        self.log("💡 Maintenez Ctrl+Space et parlez, relâchez pour transcrire")
        self.log("🛑 Ctrl+Shift+Q pour quitter")

        try:
            with keyboard.Listener(
                on_press=self.on_press,
                on_release=self.on_release
            ) as listener:
                listener.join()
        except KeyboardInterrupt:
            self.log("👋 Arrêt via Ctrl+C")


def main():
    """Point d'entrée principal"""
    print("=" * 60)
    print("🎤 Claude Voice Input - Input Vocal pour Claude Code")
    print("=" * 60)
    print()
    print("Hotkeys:")
    print("  • Ctrl+Space (maintenir) : Enregistrer")
    print("  • Relâcher Space        : Arrêter et transcrire")
    print("  • Ctrl+Shift+Q          : Quitter")
    print()
    print(f"Auto-send: {'✅ OUI' if AUTO_SEND else '❌ NON (review manuel)'}")
    print()
    print("=" * 60)
    print()

    voice_input = ClaudeVoiceInput()
    voice_input.run()


if __name__ == "__main__":
    main()
