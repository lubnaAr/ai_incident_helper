# session_state.py

from dataclasses import dataclass, field
from datetime import datetime
from typing import List

@dataclass
class IncidentSummary:
    report_id: str
    created_at: str      # "YYYY-MM-DD HH:MM:SS"
    description: str
    case: object
    compact: str = " "


@dataclass
class FeedbackRecord:
    report_id: str
    categories: List[str]
    note: str
    timestamp: str       # "YYYY-MM-DD HH:MM:SS"


class SessionState:
    def __init__(self, session_id: str, started_at: str):
        self.session_id = session_id
        self.started_at = started_at
        self.incidents: List[IncidentSummary] = []
        self.feedback: List[FeedbackRecord] = []

    def add_incident(self, report_id: str, description: str, case: object, compact: str):
        """Store one incident in short-term memory."""
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        summary = IncidentSummary(
            report_id=report_id,
            created_at=created_at,
            description=description,
            case=case,
            compact=compact,
        )
        self.incidents.append(summary)

    def last_incident(self):
        """Return the most recent IncidentSummary, or None."""
        if not self.incidents:
            return None
        return self.incidents[-1]

    def incidents_today(self) -> List[IncidentSummary]:
        """Return all incidents from *today* (by date)."""
        today = datetime.now().strftime("%Y-%m-%d")
        return [inc for inc in self.incidents if inc.created_at.startswith(today)]

    def add_feedback(self, report_id: str, categories: List[str], user_note: str):
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        fb = FeedbackRecord(
            report_id=report_id,
            categories=categories,
            note=user_note,
            timestamp=ts,
        )
        self.feedback.append(fb)