from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    analytics,
    api_keys,
    assets,
    auth,
    product_variants,
    products,
    roles,
    storefront,
    tenants,
    tryon_sessions,
    uploads,
    users,
)

api_router = APIRouter()

api_router.include_router(auth.router)
api_router.include_router(tenants.router)
api_router.include_router(users.router)
api_router.include_router(roles.router)
api_router.include_router(products.router)
api_router.include_router(product_variants.router)
api_router.include_router(assets.router)
api_router.include_router(uploads.router)
api_router.include_router(tryon_sessions.router)
api_router.include_router(analytics.router)
api_router.include_router(admin.router)
api_router.include_router(api_keys.router)
api_router.include_router(storefront.router)
