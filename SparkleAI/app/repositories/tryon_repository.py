import uuid
from datetime import datetime

from sqlalchemy import func, select

from app.models.tryon_session import TryonSession
from app.repositories.base_repository import BaseRepository


class TryonSessionRepository(BaseRepository[TryonSession]):
    model = TryonSession

    async def get_by_token(self, tenant_id: uuid.UUID, session_token: str) -> TryonSession | None:
        result = await self.session.execute(
            select(TryonSession).where(
                TryonSession.tenant_id == tenant_id, TryonSession.session_token == session_token
            )
        )
        return result.scalar_one_or_none()

    async def list_filtered(
        self, tenant_id: uuid.UUID, offset: int, limit: int, product_id: uuid.UUID | None
    ) -> tuple[list[TryonSession], int]:
        stmt = select(TryonSession).where(TryonSession.tenant_id == tenant_id)
        if product_id is not None:
            stmt = stmt.where(TryonSession.product_id == product_id)
        stmt = stmt.order_by(TryonSession.started_at.desc())
        return await self.paginate(stmt, offset, limit)

    async def count_started_in_range(
        self, tenant_id: uuid.UUID, date_from: datetime, date_to: datetime
    ) -> int:
        stmt = select(func.count()).where(
            TryonSession.tenant_id == tenant_id,
            TryonSession.started_at >= date_from,
            TryonSession.started_at <= date_to,
        )
        return await self.session.scalar(stmt) or 0
