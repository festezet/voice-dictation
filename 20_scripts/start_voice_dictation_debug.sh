#!/bin/bash
# Version debug du launcher - log tout dans /tmp/voice_launch_debug.log

LOG_FILE="/tmp/voice_launch_debug.log"

echo "=== $(date) ===" >> "$LOG_FILE"
echo "PWD: $(pwd)" >> "$LOG_FILE"
echo "USER: $USER" >> "$LOG_FILE"
echo "DISPLAY: $DISPLAY" >> "$LOG_FILE"
echo "XAUTHORITY: $XAUTHORITY" >> "$LOG_FILE"
echo "Args: $@" >> "$LOG_FILE"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SCRIPT_GUI="$SCRIPT_DIR/voice_dictation_gui.py"

echo "SCRIPT_DIR: $SCRIPT_DIR" >> "$LOG_FILE"
echo "SCRIPT_GUI: $SCRIPT_GUI" >> "$LOG_FILE"

# Vérifier Whisper
if curl -s http://localhost:9001/health > /dev/null 2>&1; then
    echo "Whisper: OK" >> "$LOG_FILE"
else
    echo "Whisper: NOT RUNNING, starting..." >> "$LOG_FILE"
    docker start whisper >> "$LOG_FILE" 2>&1
    sleep 3
fi

echo "Launching GUI..." >> "$LOG_FILE"
nohup python3 "$SCRIPT_GUI" >> "$LOG_FILE" 2>&1 </dev/null &
GUI_PID=$!

echo "GUI PID: $GUI_PID" >> "$LOG_FILE"

sleep 1

if ps -p $GUI_PID > /dev/null 2>&1; then
    echo "GUI process still running (PID: $GUI_PID)" >> "$LOG_FILE"
else
    echo "GUI process DIED (PID: $GUI_PID)" >> "$LOG_FILE"
fi

echo "Done." >> "$LOG_FILE"
