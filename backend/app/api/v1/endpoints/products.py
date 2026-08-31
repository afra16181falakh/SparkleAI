from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_asset_service_dep
from app.schemas.product import Product, ProductCategory, ProductListResponse
from app.services.asset_service import AssetService

router = APIRouter(prefix="/products", tags=["Products"])


@router.get("", response_model=ProductListResponse, summary="List all products")
async def list_products(
    category: Optional[str] = Query(None, description="Filter products by category (e.g. ring, necklace, earring, bracelet)"),
    asset_service: AssetService = Depends(get_asset_service_dep),
) -> ProductListResponse:
    """
    Retrieve all available jewellery products in the catalog.
    Optionally filter by category.
    """
    cat_enum: Optional[ProductCategory] = None
    if category:
        try:
            cat_enum = ProductCategory.normalize(category)
        except ValueError as ve:
            raise HTTPException(status_code=400, detail=str(ve))

    products = asset_service.list_products(category=cat_enum)
    return ProductListResponse(total=len(products), products=products)


@router.get("/{product_id}", response_model=Product, summary="Retrieve product by ID")
async def get_product(
    product_id: str,
    asset_service: AssetService = Depends(get_asset_service_dep),
) -> Product:
    """
    Retrieve metadata and asset details for a specific jewellery product by its ID.
    """
    product = asset_service.get_product_by_id(product_id)
    if not product:
        raise HTTPException(
            status_code=404,
            detail=f"Product '{product_id}' not found.",
        )
    return product
