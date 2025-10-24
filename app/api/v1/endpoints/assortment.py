"""
Assortment optimization endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from app.models.schemas import OptimizationRequest, OptimizationResponse, ErrorResponse
from app.services.assortment_service import assortment_service
from typing import Optional

router = APIRouter()

@router.post("/optimize", response_model=OptimizationResponse)
async def optimize_assortment(request: OptimizationRequest):
    """
    Optimizar surtido de una tienda
    
    Usa programación lineal para determinar qué SKUs debe tener la tienda
    maximizando ingresos esperados con restricciones de espacio y diversidad.
    """
    try:
        result = assortment_service.optimize_assortment(
            store_id=request.store_id,
            max_skus=request.max_skus,
            min_skus_categoria=request.min_skus_categoria,
            espacio_disponible_m2=request.espacio_disponible_m2
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en optimización: {str(e)}")

@router.get("/{store_id}", response_model=OptimizationResponse)
async def get_store_assortment(
    store_id: str,
    max_skus: Optional[int] = Query(None, description="Máximo de SKUs"),
    min_skus_categoria: int = Query(10, description="Mínimo por categoría")
):
    """
    Obtener surtido optimizado para una tienda (método GET)
    """
    try:
        result = assortment_service.optimize_assortment(
            store_id=store_id,
            max_skus=max_skus,
            min_skus_categoria=min_skus_categoria
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en optimización: {str(e)}")

