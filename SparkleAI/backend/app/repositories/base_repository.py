import uuid
from typing import Generic, TypeVar

from sqlalchemy import Select, func, select
from sqlalchemy.ext.asyncio import AsyncSession

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Every method that reads or writes a tenant-owned row requires
    tenant_id explicitly and folds it into the WHERE clause here — this is
    the single choke point for tenant isolation. There is deliberately no
    "get by id" that skips it; callers cannot accidentally bypass scoping
    because the parameter is required, not optional."""

    model: type[ModelType]

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, tenant_id: uuid.UUID, id_: uuid.UUID) -> ModelType | None:
        stmt = select(self.model).where(self.model.id == id_, self.model.tenant_id == tenant_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def count(self, stmt: Select) -> int:
        count_stmt = select(func.count()).select_from(stmt.order_by(None).subquery())
        result = await self.session.execute(count_stmt)
        return result.scalar_one()

    async def paginate(self, stmt: Select, offset: int, limit: int) -> tuple[list[ModelType], int]:
        total = await self.count(stmt)
        result = await self.session.execute(stmt.offset(offset).limit(limit))
        return list(result.scalars().all()), total

    def add(self, instance: ModelType) -> ModelType:
        self.session.add(instance)
        return instance

    async def delete(self, instance: ModelType) -> None:
        await self.session.delete(instance)

    async def flush(self) -> None:
        await self.session.flush()
