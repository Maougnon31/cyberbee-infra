#!/usr/bin/env bash
# =============================================================================
# CyberBee - P3 : preparation de l'hote pour cowrie-ssh
# A lancer UNE fois sur la VM hote, avant le premier `docker compose up -d`.
#   bash cowrie/init-host.sh
# =============================================================================
set -euo pipefail

cd "$(dirname "$0")/.."

# Cowrie tourne dans le conteneur sous l'UID/GID 999 (non root).
# Sans ce chown, Docker cree ./logs/cowrie en root et Cowrie ne peut pas
# ecrire cowrie.json. 755 : P5 (etl-pipeline) doit pouvoir le lire en :ro.
COWRIE_UID=999
COWRIE_GID=999

mkdir -p logs/cowrie
sudo chown -R "${COWRIE_UID}:${COWRIE_GID}" logs/cowrie
sudo chmod 755 logs/cowrie
echo "[ok] logs/cowrie pret (proprietaire ${COWRIE_UID}:${COWRIE_GID})"

# Pare-feu UFW : ouvre les ports du honeypot s'il est actif.
# (Docker publie ses ports via ses propres regles iptables, mais on garde
#  UFW coherent avec le plan d'exposition : 2222 SSH, 2223 Telnet, 8080 web.)
if command -v ufw >/dev/null 2>&1 && sudo ufw status | grep -q "Status: active"; then
  sudo ufw allow 2222/tcp comment 'CyberBee cowrie SSH'
  sudo ufw allow 2223/tcp comment 'CyberBee cowrie Telnet'
  echo "[ok] UFW : 2222/tcp et 2223/tcp autorises"
else
  echo "[info] UFW inactif ou absent : aucune regle ajoutee"
fi
