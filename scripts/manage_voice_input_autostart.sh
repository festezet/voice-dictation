#!/bin/bash
# Gestionnaire du démarrage automatique de Claude Voice Input
# Permet d'activer/désactiver le lancement au boot

set -e

AUTOSTART_FILE="$HOME/.config/autostart/claude-voice-input.desktop"
SYSTEMD_SERVICE="$HOME/.config/systemd/user/claude-voice-input.service"

show_status() {
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║     Claude Voice Input - Démarrage Automatique            ║"
    echo "╚════════════════════════════════════════════════════════════╝"
    echo ""

    # Vérifier autostart desktop
    if [ -f "$AUTOSTART_FILE" ]; then
        if grep -q "X-GNOME-Autostart-enabled=true" "$AUTOSTART_FILE"; then
            echo "🟢 Autostart Desktop : ACTIVÉ"
        else
            echo "🔴 Autostart Desktop : DÉSACTIVÉ"
        fi
    else
        echo "⚪ Autostart Desktop : NON CONFIGURÉ"
    fi

    # Vérifier systemd user service
    if [ -f "$SYSTEMD_SERVICE" ]; then
        if systemctl --user is-enabled claude-voice-input.service &>/dev/null; then
            echo "🟢 Systemd Service   : ACTIVÉ"
            if systemctl --user is-active claude-voice-input.service &>/dev/null; then
                echo "   Status           : ✅ EN COURS D'EXÉCUTION"
            else
                echo "   Status           : ⏸️  ARRÊTÉ"
            fi
        else
            echo "🔴 Systemd Service   : DÉSACTIVÉ"
        fi
    else
        echo "⚪ Systemd Service   : NON CONFIGURÉ"
    fi

    echo ""
    echo "📝 Méthode recommandée : Autostart Desktop (plus simple)"
    echo ""
}

enable_autostart() {
    echo "🔧 Activation autostart desktop..."

    if [ ! -f "$AUTOSTART_FILE" ]; then
        echo "❌ Fichier $AUTOSTART_FILE non trouvé"
        exit 1
    fi

    # Activer
    sed -i 's/X-GNOME-Autostart-enabled=false/X-GNOME-Autostart-enabled=true/' "$AUTOSTART_FILE"

    echo "✅ Autostart activé"
    echo "   Input Vocal se lancera automatiquement au prochain login"
}

disable_autostart() {
    echo "🔧 Désactivation autostart desktop..."

    if [ ! -f "$AUTOSTART_FILE" ]; then
        echo "❌ Fichier $AUTOSTART_FILE non trouvé"
        exit 1
    fi

    # Désactiver
    sed -i 's/X-GNOME-Autostart-enabled=true/X-GNOME-Autostart-enabled=false/' "$AUTOSTART_FILE"

    echo "✅ Autostart désactivé"
}

enable_systemd() {
    echo "🔧 Activation systemd user service..."

    if [ ! -f "$SYSTEMD_SERVICE" ]; then
        echo "❌ Fichier $SYSTEMD_SERVICE non trouvé"
        exit 1
    fi

    # Recharger systemd
    systemctl --user daemon-reload

    # Activer et démarrer
    systemctl --user enable claude-voice-input.service
    systemctl --user start claude-voice-input.service

    echo "✅ Service systemd activé et démarré"
    echo "   Vérifier logs : journalctl --user -u claude-voice-input.service -f"
}

disable_systemd() {
    echo "🔧 Désactivation systemd user service..."

    # Arrêter et désactiver
    systemctl --user stop claude-voice-input.service 2>/dev/null || true
    systemctl --user disable claude-voice-input.service 2>/dev/null || true

    echo "✅ Service systemd désactivé et arrêté"
}

case "${1:-status}" in
    status)
        show_status
        ;;
    enable)
        enable_autostart
        echo ""
        show_status
        ;;
    disable)
        disable_autostart
        echo ""
        show_status
        ;;
    enable-systemd)
        enable_systemd
        echo ""
        show_status
        ;;
    disable-systemd)
        disable_systemd
        echo ""
        show_status
        ;;
    *)
        echo "Usage: $0 {status|enable|disable|enable-systemd|disable-systemd}"
        echo ""
        echo "Commandes :"
        echo "  status           - Afficher l'état actuel"
        echo "  enable           - Activer autostart desktop (recommandé)"
        echo "  disable          - Désactiver autostart desktop"
        echo "  enable-systemd   - Activer systemd service (alternatif)"
        echo "  disable-systemd  - Désactiver systemd service"
        exit 1
        ;;
esac
