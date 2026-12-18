#!/usr/bin/env bash

set -euo pipefail

CONTAINER="cyberbee-wazuh-agent"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_FILE="$SCRIPT_DIR/../agent/cowrie-localfile.xml"

echo "========================================"
echo " CyberBee - Configuration Wazuh Agent"
echo "========================================"

if [ ! -f "$CONFIG_FILE" ]; then
    echo "Erreur : configuration XML introuvable."
    exit 1
fi

docker exec "$CONTAINER" test -f /var/ossec/etc/ossec.conf

if docker exec "$CONTAINER" grep -q \
    '/var/log/cowrie/cowrie.json' /var/ossec/etc/ossec.conf; then

    echo "La collecte Cowrie est deja configuree."

else

    docker exec "$CONTAINER" cp \
        /var/ossec/etc/ossec.conf \
        /var/ossec/etc/ossec.conf.bak

    docker cp "$CONFIG_FILE" \
        "$CONTAINER:/tmp/cowrie-localfile.xml"

    docker exec "$CONTAINER" sh -c \
        'printf "\n" >> /var/ossec/etc/ossec.conf
         cat /tmp/cowrie-localfile.xml >> /var/ossec/etc/ossec.conf
         rm /tmp/cowrie-localfile.xml'

    echo "Configuration Cowrie ajoutee."

fi

docker restart "$CONTAINER"

echo "Configuration terminee."
echo "Verifier le statut de l agent Wazuh."