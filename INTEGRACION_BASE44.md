# Guía de Integración con Base.44

Esta guía describe cómo integrar la API de Optimización de Surtido con la plataforma Base.44 de Flexi.

## Arquitectura de Integración

La API de Optimización de Surtido se integra con Base.44 como un servicio externo que proporciona recomendaciones inteligentes para la gestión de inventario.

```
Base.44 (Frontend) → API Optimización (Backend) → Modelos ML + Optimizador
```

## Endpoints Principales

### 1. Obtener Surtido Optimizado para una Tienda

**Endpoint**: `GET /api/v1/assortment/{store_id}`

**Uso en Base.44**: Cuando un gerente de tienda accede a la sección de "Surtido Recomendado", Base.44 realiza una llamada a este endpoint.

**Ejemplo de Implementación**:

```javascript
// En Base.44 - Módulo de Surtido
async function obtenerSurtidoOptimizado(codigoTienda) {
  const API_URL = 'https://flexi-assortment-api.onrender.com';
  
  try {
    const response = await fetch(`${API_URL}/api/v1/assortment/${codigoTienda}?max_skus=100&min_skus_categoria=10`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json'
      }
    });
    
    if (!response.ok) {
      throw new Error(`Error: ${response.status}`);
    }
    
    const data = await response.json();
    return data;
  } catch (error) {
    console.error('Error obteniendo surtido optimizado:', error);
    return null;
  }
}

// Uso
const surtido = await obtenerSurtidoOptimizado('TDA001');
console.log(`Surtido para ${surtido.store_nombre}:`, surtido.resumen);
```

**Respuesta Esperada**:

```json
{
  "store_id": "TDA001",
  "store_nombre": "Flexi Centro CDMX",
  "formato": "Flagship",
  "cluster": "Flagship Metropolitano",
  "surtido_recomendado": [
    {
      "sku": "FL015",
      "nombre": "Formal Hombre Negro",
      "categoria": "Hombre",
      "precio_base": 1549.0,
      "demanda_predicha_90d": 148.5,
      "ingresos_esperados": 92011.0,
      "espacio_m2": 0.5,
      "estado": "recomendado"
    }
  ],
  "resumen": {
    "total_skus": 100,
    "espacio_utilizado_m2": 50.0,
    "espacio_disponible_m2": 175.0,
    "utilizacion_espacio_pct": 28.57,
    "ingresos_esperados_90d": 5060286.0,
    "ingreso_promedio_por_sku": 50602.86
  },
  "por_categoria": {
    "Hombre": {
      "skus": 28,
      "ingresos_esperados": 1777366.8,
      "porcentaje_ingresos": 35.12
    }
  },
  "status": "Optimal"
}
```

### 2. Obtener Información del Cluster de una Tienda

**Endpoint**: `GET /api/v1/clusters/{store_id}`

**Uso en Base.44**: Para mostrar tiendas similares y características del cluster.

**Ejemplo de Implementación**:

```javascript
async function obtenerClusterTienda(codigoTienda) {
  const API_URL = 'https://flexi-assortment-api.onrender.com';
  
  const response = await fetch(`${API_URL}/api/v1/clusters/${codigoTienda}`);
  const data = await response.json();
  
  return {
    cluster: data.cluster_nombre,
    similares: data.similares,
    formato: data.formato,
    nse: data.nse
  };
}
```

### 3. Listar Todos los Clusters

**Endpoint**: `GET /api/v1/clusters/`

**Uso en Base.44**: Para análisis comparativo entre clusters.

## Casos de Uso en Base.44

### Caso 1: Dashboard de Gerente de Tienda

El gerente de tienda accede a su dashboard y ve:

1. **Surtido Actual vs. Recomendado**: Comparación visual de SKUs actuales vs. los recomendados por el optimizador.
2. **Ingresos Potenciales**: Proyección de ingresos a 90 días si se implementa el surtido recomendado.
3. **Acciones Sugeridas**: Lista de SKUs a agregar o remover.

**Implementación**:

```javascript
// Componente React en Base.44
function DashboardSurtido({ codigoTienda }) {
  const [surtido, setSurtido] = useState(null);
  const [loading, setLoading] = useState(true);
  
  useEffect(() => {
    async function cargarSurtido() {
      const data = await obtenerSurtidoOptimizado(codigoTienda);
      setSurtido(data);
      setLoading(false);
    }
    cargarSurtido();
  }, [codigoTienda]);
  
  if (loading) return <Spinner />;
  
  return (
    <div>
      <h2>Surtido Optimizado - {surtido.store_nombre}</h2>
      <MetricCard 
        title="SKUs Recomendados" 
        value={surtido.resumen.total_skus} 
      />
      <MetricCard 
        title="Ingresos Esperados (90d)" 
        value={`$${surtido.resumen.ingresos_esperados_90d.toLocaleString()}`} 
      />
      <CategoriasChart data={surtido.por_categoria} />
      <ProductosTable productos={surtido.surtido_recomendado} />
    </div>
  );
}
```

### Caso 2: Planificación de Transferencias

Base.44 puede usar la información de surtido optimizado para sugerir transferencias entre tiendas.

**Lógica**:

1. Obtener surtido optimizado para Tienda A
2. Obtener surtido optimizado para Tienda B
3. Identificar SKUs que Tienda A debe remover y Tienda B debe agregar
4. Sugerir transferencia de inventario

```javascript
async function sugerirTransferencias(tiendaOrigen, tiendaDestino) {
  const surtidoOrigen = await obtenerSurtidoOptimizado(tiendaOrigen);
  const surtidoDestino = await obtenerSurtidoOptimizado(tiendaDestino);
  
  // SKUs recomendados para destino
  const skusDestino = new Set(
    surtidoDestino.surtido_recomendado.map(s => s.sku)
  );
  
  // SKUs en origen que no están en su surtido optimizado
  const inventarioOrigen = await obtenerInventarioActual(tiendaOrigen);
  const skusOrigenOptimo = new Set(
    surtidoOrigen.surtido_recomendado.map(s => s.sku)
  );
  
  const transferencias = [];
  
  for (const item of inventarioOrigen) {
    if (!skusOrigenOptimo.has(item.sku) && skusDestino.has(item.sku)) {
      transferencias.push({
        sku: item.sku,
        cantidad: item.unidades,
        razon: 'No optimizado en origen, recomendado en destino'
      });
    }
  }
  
  return transferencias;
}
```

### Caso 3: Análisis de Performance por Cluster

Comparar el performance de tiendas dentro del mismo cluster.

```javascript
async function analizarCluster(codigoTienda) {
  const clusterInfo = await obtenerClusterTienda(codigoTienda);
  
  // Obtener métricas de todas las tiendas del cluster
  const metricas = await Promise.all(
    [codigoTienda, ...clusterInfo.similares].map(async (id) => {
      const surtido = await obtenerSurtidoOptimizado(id);
      return {
        tienda: id,
        ingresos_esperados: surtido.resumen.ingresos_esperados_90d,
        skus: surtido.resumen.total_skus
      };
    })
  );
  
  return {
    cluster: clusterInfo.cluster,
    tiendas: metricas,
    promedio_ingresos: metricas.reduce((sum, m) => sum + m.ingresos_esperados, 0) / metricas.length
  };
}
```

## Consideraciones de Implementación

### 1. Manejo de Errores

Siempre implementa manejo de errores robusto:

```javascript
async function obtenerSurtidoConRetry(codigoTienda, maxRetries = 3) {
  for (let i = 0; i < maxRetries; i++) {
    try {
      const surtido = await obtenerSurtidoOptimizado(codigoTienda);
      return surtido;
    } catch (error) {
      if (i === maxRetries - 1) throw error;
      await new Promise(resolve => setTimeout(resolve, 1000 * (i + 1)));
    }
  }
}
```

### 2. Caching

Para reducir latencia y costos, implementa caching de resultados:

```javascript
const cache = new Map();
const CACHE_TTL = 1000 * 60 * 60; // 1 hora

async function obtenerSurtidoCached(codigoTienda) {
  const cacheKey = `surtido_${codigoTienda}`;
  const cached = cache.get(cacheKey);
  
  if (cached && Date.now() - cached.timestamp < CACHE_TTL) {
    return cached.data;
  }
  
  const data = await obtenerSurtidoOptimizado(codigoTienda);
  cache.set(cacheKey, { data, timestamp: Date.now() });
  
  return data;
}
```

### 3. Loading States

Muestra estados de carga apropiados, ya que la optimización puede tardar algunos segundos:

```javascript
function SurtidoOptimizado({ tienda }) {
  const [estado, setEstado] = useState('idle'); // idle, loading, success, error
  
  async function optimizar() {
    setEstado('loading');
    try {
      const resultado = await obtenerSurtidoOptimizado(tienda);
      setEstado('success');
      // ... procesar resultado
    } catch (error) {
      setEstado('error');
    }
  }
  
  return (
    <div>
      {estado === 'loading' && <p>Optimizando surtido...</p>}
      {estado === 'error' && <p>Error al optimizar. Intenta nuevamente.</p>}
      {/* ... */}
    </div>
  );
}
```

## Seguridad

### Autenticación (Opcional)

Si decides agregar autenticación a la API:

```javascript
const API_KEY = process.env.FLEXI_API_KEY;

async function obtenerSurtidoOptimizado(codigoTienda) {
  const response = await fetch(`${API_URL}/api/v1/assortment/${codigoTienda}`, {
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${API_KEY}`
    }
  });
  // ...
}
```

## Monitoreo y Logs

Implementa logging de las llamadas a la API para debugging:

```javascript
async function obtenerSurtidoOptimizado(codigoTienda) {
  console.log(`[API] Solicitando surtido para ${codigoTienda}`);
  const start = Date.now();
  
  try {
    const data = await fetch(/* ... */);
    console.log(`[API] Surtido obtenido en ${Date.now() - start}ms`);
    return data;
  } catch (error) {
    console.error(`[API] Error obteniendo surtido:`, error);
    throw error;
  }
}
```

## Próximos Pasos

1. **Implementar endpoints en Base.44** siguiendo los ejemplos de esta guía
2. **Configurar variables de entorno** con la URL de la API
3. **Desarrollar UI** para mostrar resultados de optimización
4. **Implementar caching** para mejorar performance
5. **Agregar analytics** para medir el impacto de las recomendaciones

## Soporte

Para dudas o problemas con la integración, consulta:

- `README.md` - Documentación general de la API
- `DEPLOYMENT.md` - Guía de deployment
- Documentación interactiva: `/docs` endpoint de la API

