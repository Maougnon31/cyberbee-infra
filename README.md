# CyberBee — Infrastructure & Confinement (P2)

## 1. Architecture Réseau & Services
L'environnement repose sur deux réseaux Docker isolés sur la VM hôte (`192.168.95.129`) :
- **`net_piege` (`172.28.10.0/24` / bridge `br-piege`)** : Zone exposée, bloquée en sortie via `iptables` (`DOCKER-USER`).
  - `cowrie-ssh` (`172.28.10.10`) : Honeypot SSH exposé sur le port **2222**.
  - `fake-web` (`172.28.10.11`) : Leurre HTTP exposé sur le port **8080** (dossier `./fake-web`).
- **`net_interne` (`172.28.20.0/24` / `internal: true`)** : Zone sécurisée sans accès Internet.
  - `etl-pipeline` (`172.28.20.10`) : Collecteur Python lisant `./logs/*` en lecture seule (`:ro`).
  - `postgres-db` (`172.28.20.20`) : Base PostgreSQL 16 (identifiants dans `.env`).
  - `api-backend` (`172.28.20.30`) : API REST Python (dossier `./backend`).
  - `front-cyberbee` (`172.28.20.40`) : Interface Web Node.js exposée sur le port **3000** (dossier `./frontend`).

## 2. Commandes Quotidiennes
- **Démarrer toute la plateforme :** `docker compose up -d`
- **Vérifier l'état des conteneurs :** `docker compose ps`
- **Voir les logs en direct :** `docker compose logs -f cowrie-ssh`
- **Reconstruire après modification du code :** `docker compose up -d --build`
- **Arrêter proprement :** `docker compose down`

## 3. Procédure d'Urgence & Restauration
- **Couper immédiatement tout trafic conteneur :** `sudo iptables -I DOCKER-USER -j DROP`
- **Restaurer l'environnement propre :** Éteindre la VM (`sudo shutdown -h now`) et restaurer **`Snapshot 2 - Réseau confiné validé`** dans VMware.
