"""
Pydantic models for request/response schemas
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

# ============================================================================
# CLUSTERING SCHEMAS
# ============================================================================

class ClusterInfo(BaseModel):
    cluster_id: int
    nombre: str
    descripcion: str
    tiendas: List[str]
    caracteristicas: Dict[str, float]

class ClustersResponse(BaseModel):
    total_clusters: int
    clusters: List[ClusterInfo]

class StoreClusterResponse(BaseModel):
    codigo_tienda: str
    nombre: str
    cluster_id: int
    cluster_nombre: str
    formato: str
    nse: str
    metros_cuadrados: float
    ingresos_por_m2: float
    similares: List[str]

# ============================================================================
# FORECASTING SCHEMAS
# ============================================================================

class ForecastRequest(BaseModel):
    store_id: str = Field(..., description="Código de la tienda (ej: TDA001)")
    sku: str = Field(..., description="Código del SKU (ej: FL015)")
    days: int = Field(90, description="Días a predecir (30, 60, 90)", ge=1, le=365)

class DailyForecast(BaseModel):
    fecha: str
    unidades_predichas: float
    intervalo_confianza_min: Optional[float] = None
    intervalo_confianza_max: Optional[float] = None

class ForecastResponse(BaseModel):
    store_id: str
    sku: str
    producto: str
    categoria: str
    precio_base: float
    total_unidades_predichas: float
    ingresos_esperados: float
    confianza_modelo: float

# ============================================================================
# OPTIMIZATION SCHEMAS
# ============================================================================

class OptimizationRequest(BaseModel):
    store_id: str = Field(..., description="Código de la tienda")
    max_skus: Optional[int] = Field(None, description="Máximo de SKUs (None = automático por formato)")
    min_skus_categoria: int = Field(10, description="Mínimo de SKUs por categoría", ge=1)
    espacio_disponible_m2: Optional[float] = Field(None, description="Espacio disponible en m²")
    incluir_inventario_actual: bool = Field(False, description="Considerar inventario actual")

class SKURecomendado(BaseModel):
    sku: str
    nombre: str
    categoria: str
    precio_base: float
    demanda_predicha_90d: float
    ingresos_esperados: float
    espacio_m2: float
    estado: str  # "mantener", "agregar", "remover"

class CategoriaSurtido(BaseModel):
    skus: int
    ingresos_esperados: float
    porcentaje_ingresos: float

class OptimizationResponse(BaseModel):
    store_id: str
    store_nombre: str
    formato: str
    cluster: str
    surtido_recomendado: List[SKURecomendado]
    resumen: Dict[str, Any]
    por_categoria: Dict[str, CategoriaSurtido]
    status: str

# ============================================================================
# GENERIC RESPONSES
# ============================================================================

class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None

class SuccessResponse(BaseModel):
    message: str
    data: Optional[Dict] = None

