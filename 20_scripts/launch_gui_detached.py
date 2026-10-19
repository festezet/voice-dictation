#!/usr/bin/env python3
"""
Wrapper pour lancer voice_dictation_gui.py de manière complètement détachée
Utilisé par HomeHub v2 pour garantir que le processus reste actif
"""
import subprocess
import sys
import os

# Chemin du script GUI
script_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
gui_script = os.path.join(script_dir, "voice_dictation_gui.py")

# Configurer environnement
env = os.environ.copy()
env['DISPLAY'] = ':0'
xauth_paths = ['/run/user/1000/gdm/Xauthority', '/home/fabrice-ryzen/.Xauthority']
for xauth in xauth_paths:
    if os.path.exists(xauth):
        env['XAUTHORITY'] = xauth
        break

# Lancer avec double-fork pour détacher complètement
pid = os.fork()
if pid > 0:
    # Parent : quitter immédiatement
    sys.exit(0)

# Enfant : devenir leader de session
os.setsid()

# Second fork pour éviter d'acquérir un terminal
pid = os.fork()
if pid > 0:
    # Premier enfant : quitter
    sys.exit(0)

# Second enfant : executer le GUI
os.chdir(script_dir)
os.umask(0)

# Fermer descripteurs standards
sys.stdout.flush()
sys.stderr.flush()
with open('/dev/null', 'r') as f:
    os.dup2(f.fileno(), sys.stdin.fileno())
with open('/dev/null', 'a+') as f:
    os.dup2(f.fileno(), sys.stdout.fileno())
    os.dup2(f.fileno(), sys.stderr.fileno())

# Executer le GUI
os.execve('/usr/bin/python3', ['python3', gui_script], env)
