"""
API v1 Router
"""

from fastapi import APIRouter
from app.api.v1.endpoints import clusters, assortment

api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    clusters.router,
    prefix="/clusters",
    tags=["Clustering"]
)

api_router.include_router(
    assortment.router,
    prefix="/assortment",
    tags=["Assortment Optimization"]
)

