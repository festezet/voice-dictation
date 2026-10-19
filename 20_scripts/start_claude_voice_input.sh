#!/bin/bash
# Lanceur pour Claude Voice Input
# Lance l'application en terminal graphique pour voir les logs
# Projet : voice-dictation (PRJ-023)

# Chemin du projet
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Nom du processus à vérifier
PROCESS_NAME="claude_voice_input.py"

# Vérifier si le processus est déjà en cours
check_if_running() {
    pgrep -f "$PROCESS_NAME" > /dev/null 2>&1
}

# Fonction pour tuer le processus existant
kill_existing_process() {
    echo "Arrêt du processus existant..."
    pkill -f "$PROCESS_NAME"
    sleep 1
}

# Vérifier si déjà en cours
if check_if_running; then
    # Afficher une notification
    notify-send "Claude Voice Input" "L'application est déjà en cours. Relancement..." -i audio-input-microphone -t 3000

    # Tuer le processus existant
    kill_existing_process

    # Attendre que le processus soit terminé
    timeout=5
    while check_if_running && [ $timeout -gt 0 ]; do
        sleep 1
        timeout=$((timeout - 1))
    done

    if check_if_running; then
        notify-send "Claude Voice Input" "Erreur: impossible d'arrêter l'instance existante" -i dialog-error -t 5000
        exit 1
    fi
fi

# Ouvrir dans un terminal graphique
gnome-terminal -- bash -c "
    # Ajouter le path utilisateur pour les packages pip
    export PATH=\"\$HOME/.local/bin:\$PATH\"
    export PYTHONPATH=\"\$HOME/.local/lib/python3.10/site-packages:/usr/lib/python3/dist-packages:\$PYTHONPATH\"

    echo '================================================'
    echo '🎤 Claude Voice Input - Input Vocal Claude Code'
    echo '================================================'
    echo ''
    echo 'Démarrage de l'\''application...'
    echo ''
    python3 '$PROJECT_DIR/claude_voice_input.py'
    echo ''
    echo 'Application terminée. Appuyez sur une touche pour fermer...'
    read -n 1
" &

# Notification de succès
sleep 1
if check_if_running; then
    notify-send "Claude Voice Input" "Application démarrée avec succès" -i audio-input-microphone -t 3000
fi
