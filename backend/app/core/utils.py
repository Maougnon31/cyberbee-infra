from datetime import datetime, timezone

def utc_now() -> datetime:
    """Retourne une date UTC compatible avec les colonnes ``TIMESTAMP``."""
    return datetime.now(timezone.utc)
