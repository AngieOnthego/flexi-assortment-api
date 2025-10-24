"""
Clustering endpoints
"""

from fastapi import APIRouter, HTTPException
from app.models.schemas import ClustersResponse, StoreClusterResponse
from app.services.clustering_service import clustering_service

router = APIRouter()

@router.get("/", response_model=ClustersResponse)
async def get_all_clusters():
    """
    Obtener información de todos los clusters de tiendas
    
    Retorna segmentación de tiendas con características de cada cluster.
    """
    try:
        result = clustering_service.get_all_clusters()
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo clusters: {str(e)}")

@router.get("/{store_id}", response_model=StoreClusterResponse)
async def get_store_cluster(store_id: str):
    """
    Obtener información del cluster de una tienda específica
    
    Incluye tiendas similares (mismo cluster).
    """
    try:
        result = clustering_service.get_store_cluster(store_id)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error obteniendo cluster: {str(e)}")

