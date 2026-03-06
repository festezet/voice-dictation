#!/bin/bash
# Lance Voice Dictation GUI avec Whisper GPU

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT_GUI="$SCRIPT_DIR/voice_dictation_gui.py"
SCRIPT_CLI="$SCRIPT_DIR/voice_dictation.py"

# Vérifier si Whisper est démarré, sinon le démarrer
if ! curl -s http://localhost:9001/health > /dev/null 2>&1; then
    docker start whisper 2>/dev/null
    sleep 3
fi

# Mode GUI par defaut, CLI avec --cli
if [ "$1" = "--cli" ]; then
    gnome-terminal --title="Voice Dictation CLI" -- bash -c "python3 $SCRIPT_CLI; read -p 'Appuyez sur Entrée pour fermer...'"
else
    # Lancer avec nohup en arrière-plan complet
    nohup python3 "$SCRIPT_GUI" >/dev/null 2>&1 </dev/null &
    disown
fi
