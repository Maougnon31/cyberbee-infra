# CyberBee — Intégration Wazuh

## 1. Objectif

Intégrer Wazuh à l'infrastructure CyberBee afin de collecter,
centraliser, analyser et visualiser les événements de sécurité
générés par le honeypot Cowrie.

## 2. Architecture

Cowrie Honeypot
|
v
cowrie.json
|
v
Wazuh Agent
|
v
Wazuh Manager
|
v
Wazuh Indexer
|
v
Wazuh Dashboard

## 3. Organisation du dossier

- manager/ : configuration du serveur Wazuh.
- agent/ : configuration de l'agent CyberBee-Cowrie.
- scripts/ : automatisation du déploiement.

## 4. Prérequis

- Docker
- Docker Compose
- Ubuntu ou WSL2
- Infrastructure CyberBee opérationnelle
- 8 Go de RAM minimum pour la stack Wazuh

## 5. Collecte des journaux

Le fichier surveillé par l'agent Wazuh est :

/var/log/cowrie/cowrie.json

Les journaux sont transmis au Wazuh Manager, puis indexés
et visualisés dans Wazuh Dashboard.

## 6. Événements Cowrie

- cowrie.session.connect
- cowrie.session.closed
- cowrie.login.failed
- cowrie.login.success
- cowrie.command.input
- cowrie.client.version
- cowrie.client.kex

## 7. Validation

L'intégration locale a été testée avec succès le 16 décembre 2026.

Agent : CyberBee-Cowrie
Identifiant : 001
Version de l'agent testé : 5.0.0

Cinq événements provenant du fichier cowrie.json ont été
retrouvés dans Wazuh Dashboard après un test SSH.

## 8. Sécurité

Les mots de passe, certificats privés, jetons d'enrôlement
et journaux réels ne doivent jamais être publiés sur GitHub.

Chaque membre de l'équipe doit générer ses propres secrets.

## 9. État du projet

- [x] Déploiement local de Wazuh
- [x] Enregistrement de l'agent
- [x] Collecte des journaux Cowrie
- [x] Transmission des événements
- [x] Indexation des événements
- [x] Visualisation dans Wazuh Dashboard
- [ ] Automatisation du déploiement
- [ ] Création des règles de détection Cowrie
- [ ] Validation du déploiement sur une autre machine

## 10. Projet

CyberBee — Security Observatory
Infrastructure de cybersécurité et d'analyse des menaces.