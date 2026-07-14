import enum

from sqlalchemy import Enum as SAEnum
from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

# Explicit naming convention so Alembic autogenerate produces stable,
# predictable constraint/index names instead of dialect-generated ones.
NAMING_CONVENTION = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_N_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)
    # Without this, a server-computed column (e.g. TimestampMixin.updated_at's
    # onupdate=func.now()) is left "expired" after an UPDATE flush and needs a
    # lazy SELECT on next access — which crashes with MissingGreenlet the
    # instant a response schema (e.g. ProductOut) touches it outside an
    # awaited call, since Pydantic's serializer reads it synchronously.
    # eager_defaults fetches these via RETURNING as part of the flush itself.
    __mapper_args__ = {"eager_defaults": True}


def pg_enum(enum_cls: type[enum.Enum], name: str) -> SAEnum:
    """Postgres ENUM column bound to a Python str-Enum, storing lowercase
    .value labels (e.g. 'necklace') instead of member names."""
    return SAEnum(
        enum_cls,
        name=name,
        values_callable=lambda cls: [member.value for member in cls],
        native_enum=True,
    )
