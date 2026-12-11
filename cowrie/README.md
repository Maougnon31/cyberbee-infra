# P3 — Honeypot SSH/Telnet (Cowrie)

Cowrie simule un serveur Linux accessible en SSH et en Telnet. Il accepte les connexions des attaquants, émule un shell et journalise tout (identifiants essayés, commandes, fichiers téléchargés) en JSON pour le pipeline ETL (P5).

## En bref

| Élément | Valeur |
| :--- | :--- |
| Conteneur | `cowrie-ssh` (image `cowrie/cowrie:latest`) |
| Réseau / IP | `net_piege` — `172.28.10.10` |
| Ports hôte | `2222` → SSH · `2223` → Telnet |
| Machine simulée | `srv-web01`, Debian 12, bannière `OpenSSH_9.2p1 Debian-2+deb12u3` |
| Logs (rw P3, ro P5) | `./logs/cowrie/cowrie.json` |
| Sessions TTY + fichiers déposés | volume Docker `cowrie_data` (hors `./logs`) |

> Le port Telnet `2223` (port par défaut de Cowrie) est ajouté au plan d'adressage : à valider avec P2.

## Arborescence

```
cowrie/
├── etc/cowrie.cfg    # surcharge de config Cowrie (montée en :ro)
├── etc/userdb.txt    # comptes acceptés par le honeypot (monté en :ro)
├── init-host.sh      # prépare l'hôte : ./logs/cowrie + UFW (une seule fois)
├── test_cowrie.py    # test SSH/Telnet depuis une autre machine
└── README.md
logs/cowrie/          # cowrie.json — ignoré par Git, créé par init-host.sh
```

## Démarrage (sur la VM hôte)

```bash
git fetch && git checkout feature_honeypot
bash cowrie/init-host.sh            # une seule fois
docker compose up -d cowrie-ssh
docker compose logs -f cowrie-ssh   # attendu : "Ready to accept SSH connections" et "... Telnet connections"
```

`init-host.sh` donne `./logs/cowrie` à l'UID 999 (utilisateur de Cowrie dans le conteneur). Sans lui, Docker crée le dossier en root et Cowrie ne peut pas écrire ses logs.

## Configuration

`etc/cowrie.cfg` ne contient que ce qui change. Cowrie charge d'abord ses valeurs par défaut, puis ce fichier.

| Paramètre | Valeur | Pourquoi |
| :--- | :--- | :--- |
| `[honeypot] hostname` | `srv-web01` | Cohérent avec le leurre web `fake-web` |
| `[ssh] listen_endpoints` | `tcp:2222` | Port prévu au plan d'adressage |
| `[ssh] forwarding` | `false` | Anti-pivot : tunnels SSH (`ssh -L`) refusés |
| `[telnet] enabled` | `true` | Telnet est désactivé par défaut dans Cowrie |
| `[output_jsonlog]` | `cowrie.json` | Un événement JSON par ligne, ingéré par P5 |
| `timezone` | `UTC` | Corrélation avec Zeek/Snort (P4) |

Comptes (`etc/userdb.txt`, la première règle qui correspond s'applique) :

| Utilisateur | Mot de passe |
| :--- | :--- |
| `root` | tout **sauf** `root`, `123456` et ce qui contient `honeypot` |
| `admin` | tout **sauf** `admin` |
| `ubuntu`, `pi`, `oracle`, `tomcat` | tout |
| autre | `somepassword` uniquement |

> `cowrie.cfg` et `userdb.txt` doivent rester en **ASCII** (pas d'accents) : Cowrie lit `userdb.txt` en ASCII strict.

Après une modification : `docker compose restart cowrie-ssh`.

## Tester depuis une autre machine

```bash
pip install paramiko
python3 cowrie/test_cowrie.py 192.168.95.129
```

Résultat attendu : 3 × `[OK]` (SSH refusé avec `root/root`, SSH accepté + commandes, Telnet accepté + commandes), puis un marqueur `CYBERBEE_TEST_xxxxxx`. Sur la VM : `grep CYBERBEE_TEST_xxxxxx logs/cowrie/cowrie.json`.

À la main : `ssh -p 2222 root@192.168.95.129` (n'importe quel mot de passe sauf `root`/`123456`) et `telnet 192.168.95.129 2223`.

## Logs (pour P5)

Fichier `./logs/cowrie/cowrie.json`, rotation quotidienne (`cowrie.json.AAAA-MM-JJ`). Chaque ligne porte `session`, `protocol` (`ssh`/`telnet`), `src_ip`, `timestamp` (UTC) et `eventid`.

```bash
tail -f logs/cowrie/cowrie.json | jq -c '{timestamp, eventid, protocol, src_ip, username, password, input}'
```

| `eventid` | Champs utiles |
| :--- | :--- |
| `cowrie.session.connect` | `src_ip`, `src_port`, `dst_port` |
| `cowrie.login.failed` / `cowrie.login.success` | `username`, `password` |
| `cowrie.command.input` | `input` (commande tapée) |
| `cowrie.client.version` / `cowrie.client.kex` | client SSH, empreinte `hassh` |
| `cowrie.session.file_download` | `url`, `shasum` |
| `cowrie.session.closed` | `duration` |

## Sécurité

- Conteneur non root (UID 999), `cap_drop: ALL`, `no-new-privileges:true`, racine en lecture seule (`read_only`).
- `pids_limit: 256` et `mem_limit: 512m` contre l'épuisement des ressources.
- Tunnels SSH refusés par Cowrie, en plus du blocage de sortie iptables `DOCKER-USER` sur `br-piege`.
- Fichiers déposés par les attaquants isolés dans `cowrie_data`, jamais dans `./logs` lu par P5.

## Dépannage

| Symptôme | Solution |
| :--- | :--- |
| `PermissionError` sur `cowrie.json` | `bash cowrie/init-host.sh`, puis `docker compose restart cowrie-ssh` |
| Timeout depuis l'autre machine, mais `nc -zv 127.0.0.1 2222` OK sur l'hôte | La règle `DOCKER-USER` bloque aussi les réponses : autoriser `-m conntrack --ctstate ESTABLISHED,RELATED` avant le `DROP` de `br-piege` |
| Port 2223 fermé | Vérifier `[telnet] enabled = true`, puis redémarrer le conteneur |
| Pas de nouvelles lignes dans les logs | `docker compose logs cowrie-ssh` pour voir l'erreur au démarrage |

## État de validation

- [x] Config testée avec Cowrie : SSH (refus/acceptation/commandes), Telnet, logs JSON, tunnels refusés
- [x] `docker compose config` valide
- [ ] Conteneur démarré sur la VM hôte
- [ ] Test depuis une autre machine (`test_cowrie.py`) + vérification des logs
