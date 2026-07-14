import uuid

from app.repositories.audit_repository import AuditLogRepository
from app.utils.enums import ActorType


class AuditService:
    def __init__(self, session):
        self.repo = AuditLogRepository(session)

    def record(
        self,
        *,
        tenant_id: uuid.UUID | None,
        actor_user_id: uuid.UUID | None,
        actor_type: ActorType,
        action: str,
        entity_type: str,
        entity_id: uuid.UUID | None,
        before_state: dict | None = None,
        after_state: dict | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> None:
        self.repo.record(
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
