> .md", text="# Flexi Assortment Optimization API

**Version:** 1.0.0

API para la optimización de surtido de tiendas utilizando Machine Learning y Programación Lineal. Este sistema ayuda a determinar el catálogo de productos ideal para cada tienda, maximizando los ingresos esperados bajo restricciones de espacio y diversidad de inventario.

## Arquitectura del Sistema

El sistema se compone de tres módulos principales:

1.  **Clustering de Tiendas (K-means)**: Segmenta las tiendas en grupos homogéneos (clusters) basados en más de 20 características, incluyendo datos demográficos, de mercado, operacionales y de performance histórico. Esto permite aplicar estrategias de surtido diferenciadas.

2.  **Forecasting de Demanda (XGBoost)**: Predice la demanda diaria a nivel tienda-SKU. El modelo utiliza features temporales, de producto, de tienda (incluyendo el cluster) y datos históricos de ventas (lags, rolling means).

3.  **Optimización de Surtido (PuLP)**: Utiliza programación lineal para seleccionar el conjunto de SKUs que maximiza el margen de contribución esperado para una tienda, sujeto a un conjunto de restricciones.

## Endpoints de la API

La API expone endpoints para interactuar con los módulos de clustering y optimización.

**URL Base**: `/api/v1`

### Clustering

#### `GET /clusters/`

Obtiene la información de todos los clusters de tiendas identificados.

-   **Respuesta Exitosa (200 OK)**:

    ```json
    {
      "total_clusters": 4,
      "clusters": [
        {
          "cluster_id": 0,
          "nombre": "Flagship Regional",
          "descripcion": "Tiendas Flagship, NSE A/B, 223m² promedio",
          "tiendas": ["TDA006", "TDA007", "TDA009"],
          "caracteristicas": {
            "num_tiendas": 3.0,
            "metros_promedio": 223.33,
            "ingresos_por_m2": 32220.53
          }
        }
      ]
    }
    ```

#### `GET /clusters/{store_id}`

Obtiene la información del cluster para una tienda específica, incluyendo una lista de tiendas similares.

-   **Parámetros de URL**:
    -   `store_id` (string, requerido): El código de la tienda (ej: `TDA001`).
-   **Respuesta Exitosa (200 OK)**:

    ```json
    {
      "codigo_tienda": "TDA001",
      "nombre": "Flexi Centro CDMX",
      "cluster_id": 2,
      "cluster_nombre": "Flagship Metropolitano",
      "similares": ["TDA002", "TDA003"]
    }
    ```

### Optimización de Surtido

#### `POST /assortment/optimize`

Ejecuta el proceso de optimización de surtido para una tienda.

-   **Cuerpo de la Solicitud**:

    ```json
    {
      "store_id": "TDA001",
      "max_skus": 100,
      "min_skus_categoria": 10,
      "espacio_disponible_m2": 175.0
    }
    ```

-   **Respuesta Exitosa (200 OK)**: Devuelve el surtido recomendado con un resumen de métricas.

    ```json
    {
        "store_id": "TDA001",
        "resumen": {
            "total_skus": 100,
            "ingresos_esperados_90d": 5060286
        },
        "surtido_recomendado": [...]
    }
    ```

#### `GET /assortment/{store_id}`

Versión GET del endpoint de optimización, útil para pruebas rápidas.

-   **Parámetros de Query**:
    -   `max_skus` (integer, opcional)
    -   `min_skus_categoria` (integer, opcional)

## Instalación y Ejecución Local

1.  **Clonar el repositorio**:
    ```bash
    git clone <URL_DEL_REPOSITORIO>
    cd flexi-assortment-api
    ```

2.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Ejecutar la API**:
    ```bash
    uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
    ```

    La API estará disponible en `http://localhost:8000`.

## Pruebas Automatizadas

El proyecto incluye un conjunto de pruebas automatizadas para validar la funcionalidad de la API.

1.  **Instalar pytest**:
    ```bash
    pip install pytest
    ```

2.  **Ejecutar las pruebas**:
    ```bash
    pytest
    ```

    Las pruebas cubren los endpoints de la API, casos de éxito, errores esperados y la lógica de las restricciones de optimización.


