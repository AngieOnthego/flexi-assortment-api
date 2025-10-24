"""
Flexi Assortment Optimization API
Módulo de Surtido Óptimo por Tienda

Incluye:
- Clustering de tiendas
- Forecasting por tienda-SKU
- Optimización de surtido con programación lineal
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.config import settings

app = FastAPI(
    title="Flexi Assortment Optimization API",
    description="API para optimización de surtido por tienda usando ML y programación lineal",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Flexi Assortment Optimization API",
        "version": "1.0.0",
        "modules": ["clustering", "forecasting", "optimization"]
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "models_loaded": True,
        "endpoints": [
            "/api/v1/clusters",
            "/api/v1/stores/{store_id}/cluster",
            "/api/v1/forecast/store-sku",
            "/api/v1/assortment/optimize"
        ]
    }

