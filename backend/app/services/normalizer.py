
import hashlib
import json
from copy import deepcopy


def generate_event_uid(payload: dict) -> str:
    """
    Génère un identifiant déterministe à partir
    du contenu complet de l'événement Cowrie.
    """
    serialized = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def normalize_event(payload: dict) -> dict:
    """
    Transforme un événement Cowrie brut en événement normalisé.
    """

    if not isinstance(payload, dict):
        raise ValueError("L'événement doit être un dictionnaire.")

    event_id = payload.get("eventid")

    if not event_id:
        raise ValueError("Missing eventid field")

    if not event_id.startswith("cowrie."):
        raise ValueError(f"Unknown event type : {event_id}")

    # Retirer le préfixe cowrie.
    event_type = event_id.removeprefix("cowrie.")

    # Informations communes
    session = {
        "cowrie_id": payload.get("session"),
        "source_ip": payload.get("src_ip"),
        "protocol": payload.get("protocol"),
    }

    honeypot = {
        "sensor_id": payload.get("sensor"),
        "ip": payload.get("dst_ip"),
    }

    # Données spécifiques à chaque événement
    data = {}

    if event_type.startswith("login."):
        data = {
            "username": payload.get("username"),
            "success": event_type == "login.success",
            "auth_method": (
                "public_key"
                if payload.get("fingerprint")
                else "password"
            ),
            "password_present": bool(payload.get("password")),
            "public_key_fingerprint": payload.get("fingerprint"),
        }

    elif event_type == "command.input":
        data = {
            "command": payload.get("input"),
        }

    elif event_type == "session.connect":
        data = {
            "destination_port": payload.get("dst_port"),
            "source_port": payload.get("src_port"),
        }

    elif event_type == "session.closed":
        data = {
            "duration_ms": payload.get("duration_ms"),
        }

    elif event_type == "client.version":
        data = {
            "client_version": payload.get("version"),
        }

    elif event_type == "client.kex":
        data = {
            "hassh": payload.get("hassh"),
            "key_exchange_algorithms": payload.get("kexAlgs"),
            "encryption_algorithms": payload.get("encCS"),
        }

    elif event_type == "client.fingerprint":
        data = {
            "username": payload.get("username"),
            "fingerprint": payload.get("fingerprint"),
            "key_type": payload.get("type"),
        }

    elif event_type == "session.params":
        data = {
            "architecture": payload.get("arch"),
        }

    elif event_type == "log.closed":
        data = {
            "size": payload.get("size"),
            "duration_ms": payload.get("duration_ms"),
            "sha256": payload.get("shasum"),
        }

    else:
        # Conserver les champs spécifiques des événements
        # que nous n'avons pas encore explicitement traités.
        common_fields = {
            "session", "protocol", "src_ip", "src_port",
            "dst_ip", "dst_port", "eventid", "sensor",
            "uuid", "timestamp", "message"
        }

        data = {
            key: value
            for key, value in payload.items()
            if key not in common_fields
        }

    # Ne jamais conserver les mots de passe en clair.
    safe_raw_payload = deepcopy(payload)
    safe_raw_payload.pop("password", None)

    return {
        "event_uid": generate_event_uid(payload),
        "event_type": event_type,
        "timestamp": payload.get("timestamp"),
        "honeypot": honeypot,
        "session": session,
        "data": data,
        "raw_payload": safe_raw_payload,
    }
