"""
Configuration settings for the API
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # API Settings
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Flexi Assortment Optimization API"
    
    # CORS
    BACKEND_CORS_ORIGINS: list = ["*"]
    
    # Model paths
    KMEANS_MODEL_PATH: str = "models/kmeans_model_final.pkl"
    XGBOOST_MODEL_PATH: str = "models/xgboost_forecasting_tienda_sku.pkl"
    SCALER_PATH: str = "models/scaler_clustering_final.pkl"
    FEATURES_CLUSTERING_PATH: str = "models/features_clustering_final.pkl"
    FEATURES_FORECASTING_PATH: str = "models/features_forecasting.pkl"
    
    # Data paths
    TIENDAS_PATH: str = "data/flexi_tiendas_con_clusters_final.csv"
    PRODUCTOS_PATH: str = "data/flexi_productos_completo.csv"
    FORECASTS_PATH: str = "data/forecasts_90d_tienda_sku.csv"
    
    # Optimization parameters
    DEFAULT_FORECAST_DAYS: int = 90
    DEFAULT_MARGIN: float = 0.40
    ESPACIO_POR_SKU: float = 0.5  # m²
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

