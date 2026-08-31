from fastapi import APIRouter, Depends

from app.api.dependencies import get_asset_service_dep
from app.schemas.product import CategoryListResponse
from app.services.asset_service import AssetService

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get("", response_model=CategoryListResponse, summary="List available product categories")
async def list_categories(
    asset_service: AssetService = Depends(get_asset_service_dep),
) -> CategoryListResponse:
    """
    Retrieve all available product categories in the catalog.
    """
    categories = asset_service.list_categories()
    return CategoryListResponse(total=len(categories), categories=categories)
