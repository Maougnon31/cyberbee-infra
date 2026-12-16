
from app.services.normalizer import normalize_event


# Simulation d'un événement réel de ton fichier Cowrie
raw_event = {
    "session": "7c65e426278b",
    "protocol": "ssh",
    "src_ip": "172.28.10.1",
    "src_port": 49632,
    "dst_ip": "172.28.10.10",
    "dst_port": 2222,
    "input": "whoami",
    "eventid": "cowrie.command.input",
    "sensor": "b92d0e422b05",
    "uuid": "4707a374-f204-11f1-8767-7a0d6be6b07a",
    "timestamp": "2026-12-15T16:38:33.638157Z",
    "message": "CMD: whoami"
}

auth_event = {
    "session": "7c65e426278b",
    "protocol": "ssh",
    "src_ip": "172.28.10.1",
    "dst_ip": "172.28.10.10",
    "username": "root",
    "password": "",
    "eventid": "cowrie.login.success",
    "sensor": "b92d0e422b05",
    "timestamp": "2026-12-15T16:38:28.839034Z",
    "message": "login attempt [root/] succeeded"
}

new_session_event = {
    "session": "7c65e426278b",
    "protocol": "ssh",
    "src_ip": "172.28.10.1",
    "src_port": 49632,
    "dst_ip": "172.28.10.10",
    "dst_port": 2222,
    "eventid": "cowrie.session.connect",
    "sensor": "b92d0e422b05",
    "timestamp": "2026-12-15T16:38:27.541401Z"
}

normalized = normalize_event(auth_event)

import json

print(json.dumps(normalized, indent=4, ensure_ascii=False))
