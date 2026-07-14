import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.dependencies.db import DbSession
from app.dependencies.rbac import require_permission, require_tenant_scope
from app.dependencies.tenant import CurrentTenant, PublicTenant
from app.schemas.common import ListResponse, PaginationParams
from app.schemas.tryon_session import TryonSessionOut, TryonSessionStartRequest
from app.services.tryon_service import TryonService
from app.utils.permissions import Permission

router = APIRouter(prefix="/tryon/sessions", tags=["tryon-sessions"])


@router.post("", response_model=TryonSessionOut)
async def start_session(
    payload: TryonSessionStartRequest, session: DbSession, public_tenant: PublicTenant, request: Request
) -> TryonSessionOut:
    """Public: called by the frontend try-on engine when a shopper begins a
    session. No auth required — tenant comes from slug/subdomain resolution."""
    ip_address = request.client.host if request.client else None
    tryon_session = await TryonService(session).start_session(public_tenant.tenant_id, payload, ip_address)
    return TryonSessionOut.model_validate(tryon_session)


@router.patch("/{session_token}/end", response_model=TryonSessionOut)
async def end_session(session_token: str, session: DbSession, public_tenant: PublicTenant) -> TryonSessionOut:
    """Public, idempotent — a repeated call (e.g. a flaky network retry)
    returns the already-ended session instead of erroring."""
    tryon_session = await TryonService(session).end_session(public_tenant.tenant_id, session_token)
    return TryonSessionOut.model_validate(tryon_session)


@router.get(
    "",
    response_model=ListResponse[TryonSessionOut],
    dependencies=[Depends(require_tenant_scope), Depends(require_permission(Permission.TRYON_READ))],
)
async def list_sessions(
    session: DbSession,
    tenant_context: CurrentTenant,
    pagination: Annotated[PaginationParams, Depends()],
    product_id: uuid.UUID | None = None,
) -> ListResponse[TryonSessionOut]:
    """Admin/dashboard read of try-on sessions for the authenticated tenant."""
    sessions, total = await TryonService(session).list_sessions(
        tenant_context.tenant_id, pagination.offset, pagination.limit, product_id
    )
    return ListResponse(
        items=[TryonSessionOut.model_validate(s) for s in sessions],
        total=total,
        page=pagination.page,
        page_size=pagination.page_size,
    )
