#!/usr/bin/env python3
"""
Voice Dictation GUI - Interface graphique pour dictee vocale avec Whisper GPU
Utilise le serveur Whisper existant (localhost:9001)
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import pyaudio
import wave
import requests
import tempfile
import os
import threading
import time
import json
from datetime import datetime

# Configuration
WHISPER_API = "http://localhost:9001/v1/audio/transcriptions"
WHISPER_MODEL = "Systran/faster-whisper-base"
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK = 1024
FORMAT = pyaudio.paInt16
AUDIO_DEVICE = 4  # C270 HD WEBCAM

# Fichier de log des transcriptions
TRANSCRIPTIONS_LOG = "/data/projects/infrastructure/logs/voice_transcriptions.jsonl"


class VoiceDictationGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Dictation - Whisper GPU")
        self.root.geometry("600x500")
        self.root.configure(bg='#1a1a2e')

        # Variables
        self.recording = False
        self.audio = pyaudio.PyAudio()
        self.frames = []
        self.stream = None
        self.record_thread = None
        self.selected_device = tk.IntVar(value=AUDIO_DEVICE)
        self.use_large_model = tk.BooleanVar(value=False)
        self.last_transcription = ""  # Pour copier sans timestamp

        # Style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.configure_styles()

        # Interface
        self.create_widgets()

        # Verifier Whisper au demarrage
        self.check_whisper_status()

        # Creer dossier logs si necessaire
        log_dir = os.path.dirname(TRANSCRIPTIONS_LOG)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir, exist_ok=True)

    def configure_styles(self):
        """Configure les styles personnalises"""
        self.style.configure('Title.TLabel',
                            font=('Helvetica', 18, 'bold'),
                            foreground='#e94560',
                            background='#1a1a2e')
        self.style.configure('Status.TLabel',
                            font=('Helvetica', 10),
                            foreground='#16c79a',
                            background='#1a1a2e')
        self.style.configure('Info.TLabel',
                            font=('Helvetica', 9),
                            foreground='#a0a0a0',
                            background='#1a1a2e')
        self.style.configure('Record.TButton',
                            font=('Helvetica', 14, 'bold'),
                            padding=20)
        self.style.configure('Action.TButton',
                            font=('Helvetica', 10),
                            padding=10)

    def create_widgets(self):
        """Cree l'interface graphique"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#1a1a2e', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Titre
        title_label = ttk.Label(main_frame, text="Voice Dictation", style='Title.TLabel')
        title_label.pack(pady=(0, 5))

        subtitle_label = ttk.Label(main_frame, text="Whisper GPU - Transcription temps reel", style='Info.TLabel')
        subtitle_label.pack(pady=(0, 15))

        # Status Whisper
        self.status_frame = tk.Frame(main_frame, bg='#1a1a2e')
        self.status_frame.pack(fill=tk.X, pady=(0, 15))

        self.whisper_status = ttk.Label(self.status_frame, text="Whisper: Verification...", style='Status.TLabel')
        self.whisper_status.pack(side=tk.LEFT)

        # Frame options
        options_frame = tk.LabelFrame(main_frame, text="Options", bg='#1a1a2e', fg='#a0a0a0',
                                      font=('Helvetica', 9))
        options_frame.pack(fill=tk.X, pady=(0, 15))

        # Selection peripherique audio
        device_frame = tk.Frame(options_frame, bg='#1a1a2e')
        device_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(device_frame, text="Micro:", bg='#1a1a2e', fg='#a0a0a0').pack(side=tk.LEFT)

        self.device_combo = ttk.Combobox(device_frame, width=40, state='readonly')
        self.device_combo.pack(side=tk.LEFT, padx=(10, 0))
        self.populate_audio_devices()

        # Option modele large
        model_frame = tk.Frame(options_frame, bg='#1a1a2e')
        model_frame.pack(fill=tk.X, padx=10, pady=5)

        self.large_check = tk.Checkbutton(model_frame, text="Utiliser modele large (plus precis, plus lent)",
                                          variable=self.use_large_model, bg='#1a1a2e', fg='#a0a0a0',
                                          selectcolor='#2a2a4e', activebackground='#1a1a2e')
        self.large_check.pack(side=tk.LEFT)

        # Bouton enregistrement
        self.record_button = tk.Button(main_frame, text="Appuyer pour parler",
                                       command=self.toggle_recording,
                                       font=('Helvetica', 14, 'bold'),
                                       bg='#16c79a', fg='white',
                                       activebackground='#13a882',
                                       width=25, height=2,
                                       cursor='hand2')
        self.record_button.pack(pady=15)

        # Indicateur d'etat
        self.state_label = ttk.Label(main_frame, text="Pret", style='Status.TLabel')
        self.state_label.pack(pady=(0, 10))

        # Zone de texte pour transcriptions
        text_frame = tk.LabelFrame(main_frame, text="Transcriptions", bg='#1a1a2e', fg='#a0a0a0',
                                   font=('Helvetica', 9))
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.text_area = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD,
                                                    font=('Consolas', 11),
                                                    bg='#0f0f1a', fg='#e0e0e0',
                                                    insertbackground='white',
                                                    height=8)
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Boutons d'action
        button_frame = tk.Frame(main_frame, bg='#1a1a2e')
        button_frame.pack(fill=tk.X)

        copy_btn = tk.Button(button_frame, text="Copier", command=self.copy_to_clipboard,
                            bg='#667eea', fg='white', font=('Helvetica', 10),
                            cursor='hand2', width=12)
        copy_btn.pack(side=tk.LEFT, padx=(0, 10))

        clear_btn = tk.Button(button_frame, text="Effacer", command=self.clear_text,
                             bg='#f59e0b', fg='white', font=('Helvetica', 10),
                             cursor='hand2', width=12)
        clear_btn.pack(side=tk.LEFT, padx=(0, 10))

        history_btn = tk.Button(button_frame, text="Historique", command=self.show_history,
                               bg='#764ba2', fg='white', font=('Helvetica', 10),
                               cursor='hand2', width=12)
        history_btn.pack(side=tk.LEFT)

        # Raccourcis clavier
        self.root.bind('<space>', lambda e: self.toggle_recording())
        self.root.bind('<Escape>', lambda e: self.root.quit())

    def populate_audio_devices(self):
        """Remplit la liste des peripheriques audio"""
        devices = []
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append(f"[{i}] {info['name']}")

        self.device_combo['values'] = devices
        # Selectionner le device par defaut
        for i, dev in enumerate(devices):
            if dev.startswith(f"[{AUDIO_DEVICE}]"):
                self.device_combo.current(i)
                break

        self.device_combo.bind('<<ComboboxSelected>>', self.on_device_change)

    def on_device_change(self, event):
        """Change le peripherique audio selectionne"""
        selection = self.device_combo.get()
        device_id = int(selection.split(']')[0].replace('[', ''))
        self.selected_device.set(device_id)

    def check_whisper_status(self):
        """Verifie si Whisper est accessible"""
        def check():
            try:
                r = requests.get("http://localhost:9001/health", timeout=2)
                self.root.after(0, lambda: self.whisper_status.config(
                    text="Whisper: Connecte", foreground='#16c79a'))
            except:
                self.root.after(0, lambda: self.whisper_status.config(
                    text="Whisper: Non accessible", foreground='#ef4444'))

        threading.Thread(target=check, daemon=True).start()

    def toggle_recording(self):
        """Bascule l'enregistrement"""
        if self.recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        """Demarre l'enregistrement"""
        if self.recording:
            return

        self.frames = []
        self.recording = True

        # Mise a jour UI
        self.record_button.config(text="Enregistrement...", bg='#ef4444')
        self.state_label.config(text="Parlez maintenant...", foreground='#ef4444')

        device_idx = self.selected_device.get()

        try:
            self.stream = self.audio.open(
                format=FORMAT,
                channels=CHANNELS,
                rate=SAMPLE_RATE,
                input=True,
                input_device_index=device_idx,
                frames_per_buffer=CHUNK
            )

            # Thread d'enregistrement
            self.record_thread = threading.Thread(target=self._record_audio, daemon=True)
            self.record_thread.start()

        except Exception as e:
            self.recording = False
            self.record_button.config(text="Appuyer pour parler", bg='#16c79a')
            self.state_label.config(text=f"Erreur: {e}", foreground='#ef4444')

    def _record_audio(self):
        """Thread d'enregistrement"""
        while self.recording:
            try:
                data = self.stream.read(CHUNK, exception_on_overflow=False)
                self.frames.append(data)
            except:
                break

    def stop_recording(self):
        """Arrete l'enregistrement et transcrit"""
        if not self.recording:
            return

        self.recording = False

        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None

        if self.record_thread:
            self.record_thread.join(timeout=1)

        # Mise a jour UI
        self.record_button.config(text="Transcription...", bg='#f59e0b')
        self.state_label.config(text="Transcription en cours...", foreground='#f59e0b')

        if not self.frames:
            self.record_button.config(text="Appuyer pour parler", bg='#16c79a')
            self.state_label.config(text="Aucun audio enregistre", foreground='#ef4444')
            return

        # Transcription dans un thread
        threading.Thread(target=self._transcribe, daemon=True).start()

    def _transcribe(self):
        """Effectue la transcription"""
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

            # Envoyer a Whisper
            model = "Systran/faster-whisper-large-v3" if self.use_large_model.get() else WHISPER_MODEL

            with open(temp_path, 'rb') as f:
                files = {'file': ('audio.wav', f, 'audio/wav')}
                data = {
                    'model': model,
                    'language': 'fr',
                    'response_format': 'json'
                }

                response = requests.post(WHISPER_API, files=files, data=data, timeout=120)

            if response.status_code == 200:
                result = response.json()
                text = result.get('text', '').strip()

                if text:
                    # Ajouter au texte
                    self.root.after(0, lambda: self._add_transcription(text))
                    # Sauvegarder
                    self._save_transcription(text, model)
                else:
                    self.root.after(0, lambda: self.state_label.config(
                        text="Aucun texte detecte", foreground='#f59e0b'))
            else:
                self.root.after(0, lambda: self.state_label.config(
                    text=f"Erreur API: {response.status_code}", foreground='#ef4444'))

        except requests.exceptions.ConnectionError:
            self.root.after(0, lambda: self.state_label.config(
                text="Whisper non accessible", foreground='#ef4444'))
        except Exception as e:
            self.root.after(0, lambda: self.state_label.config(
                text=f"Erreur: {str(e)[:30]}", foreground='#ef4444'))
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)

            # Reset UI
            self.root.after(0, lambda: self.record_button.config(
                text="Appuyer pour parler", bg='#16c79a'))

    def _add_transcription(self, text):
        """Ajoute la transcription a la zone de texte"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.text_area.insert(tk.END, f"[{timestamp}] {text}\n\n")
        self.text_area.see(tk.END)
        self.state_label.config(text="Transcription terminee", foreground='#16c79a')

        # Sauvegarder le texte brut pour la copie
        self.last_transcription = text

        # Copier automatiquement (texte brut sans timestamp)
        self.copy_last_to_clipboard()

    def _save_transcription(self, text, model):
        """Sauvegarde la transcription dans le log"""
        try:
            entry = {
                "timestamp": datetime.now().isoformat(),
                "date": datetime.now().strftime("%Y-%m-%d"),
                "time": datetime.now().strftime("%H:%M:%S"),
                "text": text,
                "model": model,
                "source": "voice_dictation_gui"
            }

            with open(TRANSCRIPTIONS_LOG, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"Erreur sauvegarde: {e}")

    def copy_last_to_clipboard(self):
        """Copie la derniere transcription (sans timestamp) dans le presse-papier"""
        if self.last_transcription:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_transcription)

    def copy_to_clipboard(self, show_message=True):
        """Copie la derniere transcription dans le presse-papier"""
        if self.last_transcription:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_transcription)
            if show_message:
                self.state_label.config(text="Copie dans le presse-papier", foreground='#16c79a')

    def clear_text(self):
        """Efface la zone de texte"""
        self.text_area.delete("1.0", tk.END)
        self.state_label.config(text="Texte efface", foreground='#16c79a')

    def show_history(self):
        """Affiche l'historique des transcriptions"""
        if not os.path.exists(TRANSCRIPTIONS_LOG):
            messagebox.showinfo("Historique", "Aucune transcription enregistree")
            return

        # Fenetre historique
        hist_window = tk.Toplevel(self.root)
        hist_window.title("Historique des transcriptions")
        hist_window.geometry("700x500")
        hist_window.configure(bg='#1a1a2e')

        # Zone de texte
        hist_text = scrolledtext.ScrolledText(hist_window, wrap=tk.WORD,
                                              font=('Consolas', 10),
                                              bg='#0f0f1a', fg='#e0e0e0')
        hist_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Charger historique (derniers 50)
        try:
            with open(TRANSCRIPTIONS_LOG, 'r', encoding='utf-8') as f:
                lines = f.readlines()[-50:]

            for line in reversed(lines):
                try:
                    entry = json.loads(line)
                    hist_text.insert(tk.END, f"[{entry.get('date', '')} {entry.get('time', '')}]\n")
                    hist_text.insert(tk.END, f"{entry.get('text', '')}\n")
                    hist_text.insert(tk.END, f"---\n\n")
                except:
                    pass
        except Exception as e:
            hist_text.insert(tk.END, f"Erreur lecture historique: {e}")

    def cleanup(self):
        """Nettoie les ressources"""
        self.recording = False
        if self.stream:
            self.stream.close()
        self.audio.terminate()


def main():
    root = tk.Tk()
    app = VoiceDictationGUI(root)

    def on_closing():
        app.cleanup()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()


if __name__ == '__main__':
    main()
