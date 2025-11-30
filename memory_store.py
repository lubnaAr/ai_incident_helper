# memory_store.py
import json
from dataclasses import asdict
from typing import List
from pathlib import Path
from session_state import IncidentSummary, FeedbackRecord

MEMORY_FILE = Path("incident_memory.jsonl")
FEEDBACK_FILE = Path("feedback_memory.jsonl")


def save_incident_to_memory(incident: IncidentSummary):
    """Append a single incident to a JSONL memory file."""
    with MEMORY_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(incident), ensure_ascii=False) + "\n")


def load_all_incidents() -> List[IncidentSummary]:
    """Load all incidents ever seen (long-term memory)."""
    if not MEMORY_FILE.exists():
        return []

    from datetime import datetime
    incidents: List[IncidentSummary] = []
    with MEMORY_FILE.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            data = json.loads(line)
            incidents.append(
                IncidentSummary(
                    report_id=data["report_id"],
                    created_at=data["created_at"],
                    description=data["description"],
                    case=None,
                )
            )
    return incidents


def save_feedback_to_memory(feedback: FeedbackRecord):
    with FEEDBACK_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(feedback), ensure_ascii=False) + "\n")