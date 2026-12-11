# Documentation Technique — Orchestration & Confinement (`docker-compose.yml`)

Ce document détaille l'architecture **Infrastructure as Code (IaC)** du projet **CyberBee**. Le fichier `docker-compose.yml` établit une topologie multi-conteneurs segmentée en deux zones réseau étanches, tout en fournissant un cadre standardisé permettant aux autres pôles (P3 à P7) d'intégrer leurs services sans compromettre la sécurité de l'hôte.

---

## 1. Architecture des Réseaux (`networks`)

L'orchestrateur déclare deux sous-réseaux Docker isolés au niveau IP (`IPAM`) afin de séparer physiquement la zone d'exposition aux attaques de la zone de traitement des données :

| Réseau | Sous-réseau | Interface / Propriété | Rôle & Sécurité |
| :--- | :--- | :--- | :--- |
| **`net_piege`** | `172.28.10.0/24` | Pont Linux nommé **`br-piege`** | **Zone exposée (Honeynet).** Le nom fixe `br-piege` permet aux règles pare-feu noyau (`iptables DOCKER-USER`) de bloquer tout trafic sortant initié par un conteneur compromis vers Internet ou vers le réseau local. |
| **`net_interne`** | `172.28.20.0/24` | **`internal: true`** | **Zone sécurisée (Data / API).** Le paramètre `internal: true` supprime toute passerelle par défaut : les conteneurs de cette zone n'ont aucun accès Internet et sont invisibles depuis `net_piege`. |

---

## 2. Service de Référence (`services` — `fake-web`)

Le service `fake-web` sert de modèle de configuration sécurisée (*Hardening*) pour l'ensemble des conteneurs qui seront ajoutés dans la zone exposée :

* **`image: nginx:alpine`** : Utilise une image Linux minimaliste (Alpine) réduisant la surface d'attaque et l'empreinte disque.
* **`container_name: fake-web`** : Attribue un nom d'hôte fixe facilitant l'administration et la résolution DNS interne.
* **`ports: ["8080:80"]`** : Expose le port `80` du conteneur sur le port `8080` de la VM hôte (autorisé par le pare-feu UFW) afin de capter le trafic HTTP externe.
* **`volumes: ["./fake-web:/usr/share/nginx/html:ro"]`** : Monte le répertoire du leurre web en **lecture seule (`:ro`)**. En cas de compromission du service web, l'attaquant ne peut ni altérer les fichiers ni écrire sur l'hôte.
* **`networks` (`ipv4_address: 172.28.10.11`)** : Assigne une adresse IP statique dans la zone piège pour garantir des règles de filtrage et une corrélation des logs prévisibles.
* **`security_opt: ["no-new-privileges:true"]`** : Interdit à tout processus du conteneur d'acquérir des privilèges supplémentaires (bloque l'élévation de privilèges via `setuid` / `sudo`).
* **`restart: unless-stopped`** : Assure la continuité de service et le redémarrage automatique du leurre après un redémarrage de la machine virtuelle.

---

## 3. Gestion de la Persistance (`volumes`)

* **`pg_data`** : Déclare un volume Docker nommé et persistant dédié au futur conteneur **PostgreSQL** (`P5`). Cela garantit la conservation des journaux d'attaques analysés et stockés en base lors de l'arrêt ou de la mise à jour des conteneurs.

---

## 4. Extensibilité Modulaire (Pôles P3 à P7)

Les emplacements réservés dans le fichier permettent à chaque équipe d'ajouter son conteneur sans modifier l'architecture réseau :

* **Dans `net_piege` (`172.28.10.0/24`) :**
  * `cowrie-ssh` (`172.28.10.10`) — Honeypot SSH (`2222`) & Telnet (`2223`) interactif (P3) — détails dans `cowrie/README.md`
  * `zeek-ids` (`172.28.10.12`) & `snort-ids` (`172.28.10.13`) — Sondes réseau passives (P4)
* **Dans `net_interne` (`172.28.20.0/24`) :**
  * `etl-pipeline` (`172.28.20.10`) & `postgres-db` (`172.28.20.20`) — Ingestion et stockage (P5)
  * `api-backend` (`172.28.20.30`) — API REST d'accès aux données (P6)
  * `front-cyberbee` (`172.28.20.40`) — Tableau de bord de visualisation (P7)
