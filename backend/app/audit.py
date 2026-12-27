import json
from typing import Any

from sqlalchemy.orm import Session

from .models import AuditEvent


def record_audit_event(
    db: Session,
    *,
    actor_user_id: int | None,
    event_type: str,
    resource_type: str,
    resource_id: str | None = None,
    outcome: str = "success",
    details: dict[str, Any] | None = None,
) -> AuditEvent:
    event = AuditEvent(
        actor_user_id=actor_user_id,
        event_type=event_type,
        resource_type=resource_type,
        resource_id=resource_id,
        outcome=outcome,
        details=json.dumps(details or {}, ensure_ascii=False, sort_keys=True),
    )
    db.add(event)
    db.flush()
    return event
