# Session 2025-12-27 - Ajout Parakeet TDT v3 (Alternative Whisper)

**Date** : 2025-12-27 18:30 - 23:15
**Durée** : ~4h45 (dont 4h téléchargement image)
**Objectif** : Ajouter Parakeet TDT v3 comme alternative à Whisper pour Claude Code voice input

## 🎯 Contexte

L'utilisateur a demandé d'installer le Docker `crystalin/parakeet-tdt-v3` comme alternative à Whisper pour la transcription audio, notamment pour l'utiliser avec Claude Code voice input.

**Parakeet TDT v3** :
- Modèle ASR NVIDIA de 600M paramètres
- Support de 25 langues européennes (dont français)
- Alternative moderne à Whisper
- API compatible pour transcription

## 🔧 Solution Implémentée

### 1. Configuration Docker Compose

**Fichier modifié** : `/data/projects/infrastructure/docker-compose/ai-stack.yml`
**Backup créé** : `ai-stack.yml.backup-2025-12-27`

Ajout du service `parakeet` avec :
```yaml
parakeet:
  image: crystalin/parakeet-tdt-v3:latest
  container_name: parakeet
  restart: unless-stopped
  environment:
    - NVIDIA_VISIBLE_DEVICES=all
    - NVIDIA_DRIVER_CAPABILITIES=compute,utility
  volumes:
    - /data/docker/volumes/parakeet_cache:/cache
    - /data/media/youtube:/youtube
  ports:
    - 9002:8000  # HTTP API (9002 pour éviter conflit avec Whisper sur 9001)
    - 50051:50051  # gRPC API
  deploy:
    resources:
      reservations:
        devices:
          - driver: nvidia
            count: 1
            capabilities: [gpu]
  networks:
    - ai_net
```

### 2. Documentation Ajoutée

Ajout dans les commentaires de `ai-stack.yml` :
- Section "ACCÈS AUX INTERFACES" : ajout Parakeet API sur port 9002
- Section "TRANSCRIPTION AVEC PARAKEET" : exemple curl d'utilisation
- Section "OPTIMISATION GTX 1080" : mention du modèle Parakeet (600M params, GPU, 25 langues)

### 3. Téléchargement de l'Image

**Statut** : ⏸️ **Non terminé** (interrompu par utilisateur)

Tentatives de téléchargement :
- Première tentative : Échec réseau IPv6 après 4h de retry
- Deuxième tentative : Téléchargement lent (plusieurs couches téléchargées mais non finalisé)

**Raison de l'interruption** :
- Téléchargement très lent (probablement grosse layer avec modèle complet)
- Image volumineuse estimée (contient le modèle de 600M paramètres)

## 📊 Résultats

### ✅ Complété
- [x] Backup du fichier `ai-stack.yml`
- [x] Ajout du service Parakeet dans Docker Compose
- [x] Configuration GPU CUDA (comme Whisper)
- [x] Mapping ports (9002 HTTP, 50051 gRPC)
- [x] Documentation des commandes d'utilisation

### ⏸️ En attente
- [ ] Téléchargement complet de l'image Docker
- [ ] Démarrage du container Parakeet
- [ ] Test de l'API de transcription
- [ ] Validation avec Claude Code voice input

## 🔍 Découvertes

### Images Docker alternatives trouvées
- `marcpope/parakeet-api` : Alternative sur Docker Hub
- FastAPI wrappers : Projets GitHub `maciello/parakeet-tdt-0.6b-v3-fastapi` et `Shadowfita/parakeet-tdt-0.6b-v2-fastapi`
- Modal Platform : Déploiement cloud de Parakeet

### Spécifications Parakeet TDT v3
- **Port HTTP par défaut** : 9000 (NIM), 8000 (cette image)
- **Port gRPC par défaut** : 50051
- **Variables d'environnement** : `NIM_HTTP_API_PORT`, `NIM_GRPC_API_PORT`
- **Performance** : Top 1 du leaderboard Hugging Face Open ASR (juin 2025)

## 📝 Prochaines Étapes

Pour compléter l'installation :

1. **Terminer le téléchargement** :
   ```bash
   docker pull crystalin/parakeet-tdt-v3:latest
   ```

2. **Démarrer le service** :
   ```bash
   cd /data/projects/infrastructure
   docker-compose -f docker-compose/ai-stack.yml up -d parakeet
   ```

3. **Tester l'API** :
   ```bash
   curl -X POST http://localhost:9002/transcribe \
     -F "file=@audio.mp3" -F "language=fr"
   ```

4. **Vérifier utilisation GPU** :
   ```bash
   nvidia-smi  # Pendant transcription
   ```

5. **Intégrer avec Claude Code voice input** (si API validée)

## 🆕 Alternative Recommandée

Si le téléchargement de `crystalin/parakeet-tdt-v3` reste problématique :

**Option 1** : Utiliser le wrapper FastAPI officiel
- Repository : https://github.com/maciello/parakeet-tdt-0.6b-v3-fastapi
- Build personnalisé avec modèle Hugging Face
- Plus de contrôle sur la configuration

**Option 2** : Utiliser `marcpope/parakeet-api`
- Image plus légère potentiellement
- À tester

**Option 3** : Rester sur Whisper
- Fonctionne déjà parfaitement
- GPU activé, rapide (~50x vs CPU)
- Port 9001 déjà configuré

## 📚 Références

- [nvidia/parakeet-tdt-0.6b-v3 · Hugging Face](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)
- [GitHub - maciello/parakeet-tdt-0.6b-v3-fastapi](https://github.com/maciello/parakeet-tdt-0.6b-v3-fastapi)
- [Getting Started — NVIDIA NIM Riva ASR](https://docs.nvidia.com/nim/riva/asr/latest/getting-started.html)
- [Docker Hub - marcpope/parakeet-api](https://hub.docker.com/r/marcpope/parakeet-api)

## 🎓 Lessons Learned

- **Téléchargement Docker** : Les images contenant des modèles d'IA complets peuvent être très volumineuses (>5 GB estimé)
- **Erreurs IPv6** : Problème récurrent avec Docker pull sur cette connexion
- **Ports** : Importance de mapper sur des ports différents pour éviter les conflits (9001 Whisper, 9002 Parakeet)
- **GPU partagé** : Plusieurs containers peuvent partager le même GPU avec NVIDIA runtime

---

**Statut final** : Configuration prête, téléchargement à finaliser
**Fichiers modifiés** : 1 (ai-stack.yml)
**Impact infrastructure** : Aucun (service non démarré)
