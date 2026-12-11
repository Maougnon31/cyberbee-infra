# CyberBee — Infrastructure & Confinement (P2)

## 1. Architecture Réseau
L'infrastructure isole les services exposés aux attaques de la zone d'analyse interne sur l'hôte Linux (`192.168.95.129`) :
- **`net_piege` (`172.28.10.0/24` / bridge `br-piege`)** : Zone exposée aux attaquants, verrouillée en sortie via `iptables` (`DOCKER-USER`).
  - `fake-web` (`172.28.10.11`) : Leurre HTTP actif sur le port **8080** (`./fake-web`).
- **`net_interne` (`172.28.20.0/24` / `internal: true`)** : Zone privée sans accès Internet.

## 2. Plan d'Adressage & Règles d'Ajout (P3 à P7)
Pour intégrer votre service dans `docker-compose.yml`, créez votre dossier à la racine et respectez strictement ces plages IP et règles de sécurité :

| Pôle | Service | Réseau | IP Fixe | Port Hôte | Dossiers / Volumes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P3** | `cowrie-ssh` | `net_piege` | `172.28.10.10` | `2222:2222` (SSH) + `2223:2223` (Telnet) | `./cowrie` & `./logs/cowrie` — voir [`cowrie/README.md`](cowrie/README.md) |
| **P4** | `zeek-ids` | `net_piege` | `172.28.10.12` | *Aucun* | `./zeek` & `./logs/zeek` |
| **P4** | `snort-ids` | `net_piege` | `172.28.10.13` | *Aucun* | `./snort` & `./logs/snort` |
| **P5** | `etl-pipeline` | `net_interne` | `172.28.20.10` | *Aucun* | `./pipeline` + `./logs/*` en **`:ro`** |
| **P5** | `postgres-db` | `net_interne` | `172.28.20.20` | *Aucun* | Volume `pg_data` + `env_file: .env` |
| **P6** | `api-backend` | `net_interne` | `172.28.20.30` | *Aucun* | `./backend` |
| **P7** | `front-cyberbee` | `net_interne` | `172.28.20.40` | `3000:3000` | `./frontend` |

### Règles de sécurité obligatoires dans `docker-compose.yml`
1. **Confinement réseau :** Ne jamais rattacher un conteneur de `net_piege` à `net_interne`.
2. **Lecture seule (`:ro`) :** Le pipeline ETL (`P5`) doit uniquement monter les dossiers `./logs/*` en lecture seule (`:ro`).
3. **Privilèges :** Ajouter `security_opt: [no-new-privileges:true]` sur chaque nouveau service.
4. **Secrets :** Ne jamais écrire de mot de passe en dur ; utiliser le fichier `.env` (ignoré par Git).

## 3. Commandes Quotidiennes
- **Lancer la plateforme :** `docker compose up -d`
- **Vérifier les conteneurs :** `docker compose ps`
- **Arrêter proprement :** `docker compose down`
