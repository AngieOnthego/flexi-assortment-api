# Guía de Deployment en Render

Esta guía describe los pasos necesarios para desplegar la API de Optimización de Surtido en Render.

## Requisitos Previos

1. Cuenta en [Render.com](https://render.com)
2. Repositorio Git con el código del proyecto
3. Acceso a GitHub/GitLab/Bitbucket

## Pasos para el Deployment

### 1. Preparar el Repositorio

Asegúrate de que tu repositorio contenga los siguientes archivos:

- `requirements.txt` - Dependencias de Python
- `render.yaml` - Configuración de Render
- `.gitignore` - Archivos a ignorar en Git
- `models/` - Directorio con modelos ML (.pkl)
- `data/` - Directorio con datos CSV

### 2. Crear Web Service en Render

1. Inicia sesión en [Render Dashboard](https://dashboard.render.com)
2. Click en **"New +"** → **"Web Service"**
3. Conecta tu repositorio Git
4. Configura el servicio:

   - **Name**: `flexi-assortment-api`
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance Type**: Free (o plan pagado según necesidades)

5. Click en **"Create Web Service"**

### 3. Variables de Entorno (Opcional)

Si necesitas configurar variables de entorno:

1. Ve a la pestaña **"Environment"** en el dashboard de tu servicio
2. Agrega las variables necesarias:
   - `PYTHON_VERSION=3.11.0`
   - Otras variables según configuración en `app/core/config.py`

### 4. Verificar el Deployment

Una vez completado el deployment:

1. Render te proporcionará una URL pública (ej: `https://flexi-assortment-api.onrender.com`)
2. Verifica que la API está funcionando:

   ```bash
   curl https://flexi-assortment-api.onrender.com/
   ```

3. Accede a la documentación interactiva:
   - Swagger UI: `https://flexi-assortment-api.onrender.com/docs`
   - ReDoc: `https://flexi-assortment-api.onrender.com/redoc`

### 5. Health Checks

Render automáticamente verificará la salud del servicio usando el endpoint `/health` configurado en `render.yaml`.

## Integración con Base.44

Una vez desplegada la API, puedes integrarla con Base.44:

### Endpoint de Optimización

```javascript
// Ejemplo de llamada desde Base.44
const response = await fetch('https://flexi-assortment-api.onrender.com/api/v1/assortment/TDA001?max_skus=100', {
  method: 'GET',
  headers: {
    'Content-Type': 'application/json'
  }
});

const data = await response.json();
console.log('Surtido optimizado:', data);
```

### Endpoint de Clustering

```javascript
// Obtener información del cluster de una tienda
const response = await fetch('https://flexi-assortment-api.onrender.com/api/v1/clusters/TDA001');
const clusterInfo = await response.json();
console.log('Cluster:', clusterInfo.cluster_nombre);
```

## Consideraciones de Producción

### Performance

- **Free Tier**: El servicio puede entrar en "sleep" después de 15 minutos de inactividad. La primera petición después del sleep puede tardar 30-60 segundos.
- **Paid Tier**: Recomendado para producción. Mantiene el servicio siempre activo y ofrece mejor performance.

### Escalabilidad

Si el tráfico aumenta, considera:

1. Upgrade a un plan pagado con más recursos
2. Implementar caching de resultados frecuentes
3. Optimizar los modelos ML para reducir tiempo de inferencia

### Monitoreo

Render proporciona:

- Logs en tiempo real
- Métricas de CPU y memoria
- Alertas de errores

Accede a estas herramientas desde el dashboard de tu servicio.

## Actualización del Servicio

Para actualizar la API después de cambios en el código:

1. Haz commit y push de los cambios a tu repositorio Git
2. Render detectará automáticamente los cambios
3. Iniciará un nuevo deployment automáticamente
4. Una vez completado, la nueva versión estará disponible

## Troubleshooting

### Error: "Application failed to respond"

- Verifica que el comando de inicio sea correcto
- Revisa los logs en el dashboard de Render
- Asegúrate de que la aplicación escucha en `0.0.0.0` y el puerto `$PORT`

### Error: "Build failed"

- Verifica que `requirements.txt` esté completo
- Revisa la versión de Python especificada
- Consulta los logs de build para detalles del error

### Modelos no encontrados

- Asegúrate de que los directorios `models/` y `data/` estén en el repositorio
- Verifica que los archivos `.pkl` y `.csv` no estén en `.gitignore`

## Soporte

Para más información, consulta:

- [Documentación de Render](https://render.com/docs)
- [Documentación de FastAPI](https://fastapi.tiangolo.com)
- README.md del proyecto

