import uuid
from datetime import datetime, timezone

from app.core.exceptions import NotFoundError
from app.models.tryon_session import TryonSession
from app.repositories.product_repository import ProductRepository
from app.repositories.tryon_repository import TryonSessionRepository
from app.schemas.tryon_session import TryonSessionStartRequest
from app.utils.enums import SessionStatus


class TryonService:
    def __init__(self, session):
        self.session = session
        self.repo = TryonSessionRepository(session)
        self.product_repo = ProductRepository(session)

    async def start_session(
        self, tenant_id: uuid.UUID, payload: TryonSessionStartRequest, ip_address: str | None
    ) -> TryonSession:
        if payload.product_id is not None:
            product = await self.product_repo.get_by_id(tenant_id, payload.product_id)
            if product is None:
                raise NotFoundError(f"Product {payload.product_id} not found")

        tryon_session = TryonSession(
            tenant_id=tenant_id,
            session_token=uuid.uuid4().hex,
            shopper_ref=payload.shopper_ref,
            product_id=payload.product_id,
            device_type=payload.device_type,
            browser=payload.browser,
            os=payload.os,
            ip_address=ip_address,
            status=SessionStatus.ACTIVE,
            started_at=datetime.now(timezone.utc),
        )
        self.repo.add(tryon_session)
        await self.repo.flush()
        return tryon_session

    async def end_session(self, tenant_id: uuid.UUID, session_token: str) -> TryonSession:
        """Idempotent: calling this twice (e.g. a flaky mobile network retry)
        returns the already-ended session unchanged instead of erroring or
        recomputing duration_seconds a second time."""
        tryon_session = await self.repo.get_by_token(tenant_id, session_token)
        if tryon_session is None:
            raise NotFoundError("Try-on session not found")

        if tryon_session.status == SessionStatus.ENDED:
            return tryon_session

        now = datetime.now(timezone.utc)
        tryon_session.ended_at = now
        tryon_session.duration_seconds = int((now - tryon_session.started_at).total_seconds())
        tryon_session.status = SessionStatus.ENDED
        await self.repo.flush()
        return tryon_session

    async def get_session_or_404(self, tenant_id: uuid.UUID, session_id: uuid.UUID) -> TryonSession:
        tryon_session = await self.repo.get_by_id(tenant_id, session_id)
        if tryon_session is None:
            raise NotFoundError(f"Try-on session {session_id} not found")
        return tryon_session

    async def list_sessions(
        self, tenant_id: uuid.UUID, offset: int, limit: int, product_id: uuid.UUID | None
    ) -> tuple[list[TryonSession], int]:
        return await self.repo.list_filtered(tenant_id, offset, limit, product_id)
