import uuid

from app.models.audit_log import AuditLog
from app.utils.enums import ActorType


class AuditLogRepository:
    """Append-only: no update/delete method is exposed, by design."""

    def __init__(self, session):
        self.session = session

    def record(
        self,
        tenant_id: uuid.UUID | None,
        actor_user_id: uuid.UUID | None,
        actor_type: ActorType,
        action: str,
        entity_type: str,
        entity_id: uuid.UUID | None,
        before_state: dict | None,
        after_state: dict | None,
        ip_address: str | None,
        user_agent: str | None,
    ) -> AuditLog:
        log = AuditLog(
            tenant_id=tenant_id,
            actor_user_id=actor_user_id,
            actor_type=actor_type,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            before_state=before_state,
            after_state=after_state,
            ip_address=ip_address,
            user_agent=user_agent,
        )
        self.session.add(log)
        return log
