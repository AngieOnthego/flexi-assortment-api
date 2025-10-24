"""
Assortment Optimization Service
"""

import pandas as pd
import pickle
from pulp import *
from typing import Dict, Optional
import os

class AssortmentService:
    def __init__(self):
        self.tiendas = None
        self.productos = None
        self.forecasts = None
        self.load_data()
    
    def load_data(self):
        """Cargar datos necesarios para optimización"""
        try:
            self.tiendas = pd.read_csv('data/flexi_tiendas_con_clusters_final.csv')
            self.productos = pd.read_csv('data/flexi_productos_completo.csv')
            self.forecasts = pd.read_csv('data/forecasts_90d_tienda_sku.csv')
            print("✅ Assortment data loaded successfully")
        except Exception as e:
            print(f"❌ Error loading assortment data: {e}")
            raise
    
    def optimize_assortment(
        self,
        store_id: str,
        max_skus: Optional[int] = None,
        min_skus_categoria: int = 10,
        espacio_disponible_m2: Optional[float] = None,
        espacio_por_sku: float = 0.5,
        margen_promedio: float = 0.40
    ) -> Dict:
        """
        Optimizar surtido de una tienda usando programación lineal
        """
        # Obtener info de la tienda
        tienda_info = self.tiendas[self.tiendas['codigo_tienda'] == store_id]
        
        if tienda_info.empty:
            raise ValueError(f"Tienda {store_id} no encontrada")
        
        tienda_info = tienda_info.iloc[0]
        
        # Determinar límites por formato si no se especifican
        if max_skus is None:
            formato_limits = {
                'Flagship': 100,
                'Premium': 85,
                'Regular': 65,
                'Outlet': 55
            }
            max_skus = formato_limits.get(tienda_info['formato'], 70)
        
        if espacio_disponible_m2 is None:
            espacio_disponible_m2 = tienda_info['metros_cuadrados'] * 0.7
        
        # Obtener forecasts para esta tienda
        forecasts_tienda = self.forecasts[self.forecasts['tienda'] == store_id].copy()
        
        if forecasts_tienda.empty:
            raise ValueError(f"No hay forecasts disponibles para tienda {store_id}")
        
        # Crear problema de optimización
        prob = LpProblem(f"Optimizacion_Surtido_{store_id}", LpMaximize)
        
        # Variables de decisión
        skus = forecasts_tienda['sku'].tolist()
        x = LpVariable.dicts("sku", skus, cat='Binary')
        
        # Función objetivo: Maximizar ingresos esperados
        ingresos_dict = dict(zip(
            forecasts_tienda['sku'],
            forecasts_tienda['ingresos_esperados']
        ))
        prob += lpSum([ingresos_dict[sku] * x[sku] for sku in skus]), "Ingresos_Totales"
        
        # Restricción 1: Número máximo de SKUs
        prob += lpSum([x[sku] for sku in skus]) <= max_skus, "Max_SKUs"
        
        # Restricción 2: Espacio disponible
        prob += lpSum([x[sku] * espacio_por_sku for sku in skus]) <= espacio_disponible_m2, "Espacio"
        
        # Restricción 3: Mínimo de SKUs por categoría
        categorias = forecasts_tienda['categoria'].unique()
        for cat in categorias:
            skus_cat = forecasts_tienda[forecasts_tienda['categoria'] == cat]['sku'].tolist()
            prob += lpSum([x[sku] for sku in skus_cat]) >= min_skus_categoria, f"Min_SKUs_{cat}"
        
        # Restricción 4: SKUs core obligatorios (top 20)
        top_skus = self.forecasts.groupby('sku')['ingresos_esperados'].sum().nlargest(20).index.tolist()
        for sku in top_skus:
            if sku in skus:
                prob += x[sku] == 1, f"Core_SKU_{sku}"
        
        # Resolver
        prob.solve(PULP_CBC_CMD(msg=0))
        
        # Extraer resultados
        skus_seleccionados = [sku for sku in skus if x[sku].varValue == 1]
        resultado = forecasts_tienda[forecasts_tienda['sku'].isin(skus_seleccionados)].copy()
        
        # Calcular métricas
        total_skus = len(skus_seleccionados)
        total_ingresos = resultado['ingresos_esperados'].sum()
        espacio_utilizado = total_skus * espacio_por_sku
        
        # Distribución por categoría
        dist_categorias = resultado.groupby('categoria').agg({
            'sku': 'count',
            'ingresos_esperados': 'sum'
        })
        dist_categorias.columns = ['num_skus', 'ingresos']
        
        # Formatear respuesta
        surtido_recomendado = []
        for _, row in resultado.iterrows():
            surtido_recomendado.append({
                'sku': row['sku'],
                'nombre': row['nombre'],
                'categoria': row['categoria'],
                'precio_base': float(row['precio_base']),
                'demanda_predicha_90d': float(row['demanda_90d']),
                'ingresos_esperados': float(row['ingresos_esperados']),
                'espacio_m2': espacio_por_sku,
                'estado': 'recomendado'
            })
        
        por_categoria = {}
        for cat in dist_categorias.index:
            por_categoria[cat] = {
                'skus': int(dist_categorias.loc[cat, 'num_skus']),
                'ingresos_esperados': float(dist_categorias.loc[cat, 'ingresos']),
                'porcentaje_ingresos': float(dist_categorias.loc[cat, 'ingresos'] / total_ingresos * 100)
            }
        
        return {
            'store_id': store_id,
            'store_nombre': tienda_info['nombre'],
            'formato': tienda_info['formato'],
            'cluster': tienda_info['cluster_nombre'],
            'surtido_recomendado': surtido_recomendado,
            'resumen': {
                'total_skus': total_skus,
                'espacio_utilizado_m2': espacio_utilizado,
                'espacio_disponible_m2': espacio_disponible_m2,
                'utilizacion_espacio_pct': (espacio_utilizado / espacio_disponible_m2 * 100),
                'ingresos_esperados_90d': float(total_ingresos),
                'ingreso_promedio_por_sku': float(total_ingresos / total_skus) if total_skus > 0 else 0
            },
            'por_categoria': por_categoria,
            'status': LpStatus[prob.status]
        }

# Singleton instance
assortment_service = AssortmentService()

