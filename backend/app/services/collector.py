
import json
import logging
from pathlib import Path
from typing import Iterator

from app.services.normalizer import normalize_event

logger = logging.getLogger(__name__)

COWRIE_LOG_PATH = Path("/data/cowrie/cowrie.json")


def collect_events(
    log_path: Path = COWRIE_LOG_PATH,
    offset: int = 0
) -> tuple[list[dict], int]:
    """
    Lit les nouvelles lignes du fichier Cowrie.

    offset : position à partir de laquelle lire.
    Retourne les événements normalisés et le nouvel offset.
    """

    if not log_path.exists():
        logger.warning("Fichier Cowrie introuvable : %s", log_path)
        return [], offset

    events = []

    with log_path.open("r", encoding="utf-8") as file:
        file.seek(offset)

        while True:
            position = file.tell()
            line = file.readline()

            if not line:
                break

            # Ne pas avancer au-delà d'une ligne incomplète.
            if not line.endswith("\n"):
                file.seek(position)
                break

            try:
                raw_event = json.loads(line)

                normalized_event = normalize_event(raw_event)

                events.append(normalized_event)

            except json.JSONDecodeError:
                logger.warning("Ligne JSON invalide ignorée.")

            except ValueError as error:
                logger.warning("Événement invalide : %s", error)

        new_offset = file.tell()

    return events, new_offset
