#!/usr/bin/env bash

set -euo pipefail

echo "========================================"
echo " CyberBee - Test de collecte Cowrie"
echo "========================================"

docker exec cyberbee-wazuh-agent \
    sh -c 'tail -n 10 /var/log/cowrie/cowrie.json'

echo "========================================"
echo " Verification terminee"
echo "========================================"