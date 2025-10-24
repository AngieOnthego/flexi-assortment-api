"""
Clustering service - Segmentación de tiendas
"""

import pandas as pd
import pickle
from typing import Dict, List
import os

class ClusteringService:
    def __init__(self):
        self.model = None
        self.scaler = None
        self.features = None
        self.tiendas = None
        self.cluster_nombres = None
        self.load_models()
    
    def load_models(self):
        """Cargar modelos y datos de clustering"""
        try:
            # Cargar modelo K-means
            with open('models/kmeans_model_final.pkl', 'rb') as f:
                self.model = pickle.load(f)
            
            # Cargar scaler
            with open('models/scaler_clustering_final.pkl', 'rb') as f:
                self.scaler = pickle.load(f)
            
            # Cargar features
            with open('models/features_clustering_final.pkl', 'rb') as f:
                self.features = pickle.load(f)
            
            # Cargar nombres de clusters
            with open('models/cluster_nombres_final.pkl', 'rb') as f:
                self.cluster_nombres = pickle.load(f)
            
            # Cargar datos de tiendas
            self.tiendas = pd.read_csv('data/flexi_tiendas_con_clusters_final.csv')
            
            print("✅ Clustering models loaded successfully")
        except Exception as e:
            print(f"❌ Error loading clustering models: {e}")
            raise
    
    def get_all_clusters(self) -> Dict:
        """Obtener información de todos los clusters"""
        clusters_info = []
        
        for cluster_id in sorted(self.tiendas['cluster'].unique()):
            cluster_data = self.tiendas[self.tiendas['cluster'] == cluster_id]
            
            clusters_info.append({
                'cluster_id': int(cluster_id),
                'nombre': self.cluster_nombres.get(cluster_id, f"Cluster {cluster_id}"),
                'descripcion': self._get_cluster_description(cluster_id),
                'tiendas': cluster_data['codigo_tienda'].tolist(),
                'caracteristicas': {
                    'num_tiendas': len(cluster_data),
                    'metros_promedio': float(cluster_data['metros_cuadrados'].mean()),
                    'ingresos_por_m2': float(cluster_data['ingresos_por_m2'].mean()),
                    'ticket_promedio': float(cluster_data['ticket_promedio'].mean()),
                    'rotacion_promedio': float(cluster_data['rotacion_inventario'].mean())
                }
            })
        
        return {
            'total_clusters': len(clusters_info),
            'clusters': clusters_info
        }
    
    def get_store_cluster(self, store_id: str) -> Dict:
        """Obtener información del cluster de una tienda específica"""
        tienda = self.tiendas[self.tiendas['codigo_tienda'] == store_id]
        
        if tienda.empty:
            raise ValueError(f"Tienda {store_id} no encontrada")
        
        tienda = tienda.iloc[0]
        cluster_id = tienda['cluster']
        
        # Encontrar tiendas similares (mismo cluster)
        similares = self.tiendas[
            (self.tiendas['cluster'] == cluster_id) & 
            (self.tiendas['codigo_tienda'] != store_id)
        ]['codigo_tienda'].tolist()
        
        return {
            'codigo_tienda': tienda['codigo_tienda'],
            'nombre': tienda['nombre'],
            'cluster_id': int(cluster_id),
            'cluster_nombre': self.cluster_nombres.get(cluster_id, f"Cluster {cluster_id}"),
            'formato': tienda['formato'],
            'nse': tienda['nse'],
            'metros_cuadrados': float(tienda['metros_cuadrados']),
            'ingresos_por_m2': float(tienda['ingresos_por_m2']),
            'similares': similares
        }
    
    def _get_cluster_description(self, cluster_id: int) -> str:
        """Generar descripción del cluster"""
        cluster_data = self.tiendas[self.tiendas['cluster'] == cluster_id]
        
        formato_dom = cluster_data['formato'].mode()[0]
        nse_dom = cluster_data['nse'].mode()[0]
        metros_prom = cluster_data['metros_cuadrados'].mean()
        
        return f"Tiendas {formato_dom}, NSE {nse_dom}, {metros_prom:.0f}m² promedio"

# Singleton instance
clustering_service = ClusteringService()

