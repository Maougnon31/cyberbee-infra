
from pathlib import Path

# from app.services.collector import collect_events
from app.services.collector import collect_events

log_file = Path("test_cowrie.json")

# Première lecture
events, offset = collect_events(log_file)

print("Événements récupérés :", len(events))

for event in events:
    print(event["event_type"])

print("Nouvel offset :", offset)

# Deuxième lecture : aucune nouvelle ligne
events, new_offset = collect_events(log_file, offset)

print("Nouveaux événements :", len(events))
