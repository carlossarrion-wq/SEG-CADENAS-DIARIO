# Dashboard de Procesos Batch

Dashboard interactivo para monitorear y analizar ejecuciones de procesos batch, basado en el estilo y look&feel del AWS Bedrock Usage Dashboard.

## 📋 Descripción

Este dashboard proporciona una visualización completa de las ejecuciones de procesos batch, incluyendo:

- **Resumen General**: Métricas clave, alertas y tendencias
- **Análisis Diario**: Estadísticas y gráficos por día
- **Análisis por Job**: Rendimiento individual de cada proceso
- **Detalles de Ejecuciones**: Tabla detallada de las últimas ejecuciones

## 🎨 Características

- ✅ Diseño moderno basado en AWS Bedrock Dashboard
- ✅ Visualizaciones interactivas con Chart.js
- ✅ 4 pestañas de análisis diferentes
- ✅ Exportación de datos a CSV
- ✅ Responsive design para móviles y tablets
- ✅ Datos sintéticos de 2000 ejecuciones sobre 90 días
- ✅ Alertas inteligentes basadas en tasas de éxito

## 📁 Archivos del Proyecto

```
.
├── batch_dashboard.html              # Dashboard principal (HTML + CSS + JavaScript)
├── batch_jobs_synthetic_data.json    # Datos sintéticos generados
├── generate_synthetic_data.py        # Script para generar datos sintéticos
├── extract_batch_data.py             # Script para extraer datos del Excel real
├── start_dashboard.py                # Servidor HTTP para el dashboard
├── Jobs_cadena_batch.xlsx            # Archivo Excel con datos reales
└── README_DASHBOARD.md               # Este archivo
```

## 🚀 Uso

### Opción 1: Usar con Datos Sintéticos (Recomendado para pruebas)

1. **Generar datos sintéticos** (ya generados):
   ```bash
   python3 generate_synthetic_data.py
   ```
   Esto crea `batch_jobs_synthetic_data.json` con 2000 registros de prueba.

2. **Iniciar el servidor del dashboard**:
   ```bash
   python3 start_dashboard.py
   ```
   Esto iniciará un servidor HTTP local en el puerto 8000 y abrirá automáticamente el dashboard en tu navegador.
   
   **IMPORTANTE**: Debes usar el servidor HTTP para evitar problemas de CORS. No abras el archivo HTML directamente.

### Opción 2: Usar con Datos Reales del Excel

1. **Extraer datos del Excel**:
   ```bash
   python3 extract_batch_data.py
   ```
   Esto crea `batch_jobs_data.json` con los datos reales.

2. **Modificar el dashboard** para usar los datos reales:
   En `batch_dashboard.html`, línea ~665, cambiar:
   ```javascript
   const response = await fetch('batch_jobs_synthetic_data.json');
   ```
   por:
   ```javascript
   const response = await fetch('batch_jobs_data.json');
   ```

3. **Iniciar el servidor del dashboard**:
   ```bash
   python3 start_dashboard.py
   ```

## 📊 Estructura de Datos

El archivo JSON contiene dos secciones principales:

### 1. Jobs (Array de ejecuciones)
```json
{
  "fecha_ini": "2025-08-07",
  "job_name": "ZLE_VOLCADO_B7031",
  "job_number": "12345678",
  "fecha_inicio": "2025-08-07",
  "hora_inicio": "21:07:36",
  "fecha_fin": "2025-08-07",
  "hora_fin": "21:10:15",
  "status": "F",
  "registros": 1234,
  "duration_minutes": 2.65
}
```

### 2. Analysis (Estadísticas agregadas)
```json
{
  "summary": {
    "total_jobs": 2000,
    "unique_job_names": 15,
    "date_range": { "start": "2025-08-07", "end": "2025-11-05" },
    "status_counts": { "F": 1712, "E": 183, "C": 68, "A": 37 }
  },
  "daily_stats": [...],
  "job_name_stats": [...]
}
```

## 🎯 Estados de Ejecución

- **F** (Finished): Ejecución exitosa ✅
- **E** (Error): Ejecución con error ❌
- **C** (Cancelled): Ejecución cancelada ⚠️
- **A** (Aborted): Ejecución abortada 🛑

## 📈 Métricas Principales

1. **Total de Ejecuciones**: Número total de jobs ejecutados
2. **Tasa de Éxito**: Porcentaje de ejecuciones exitosas
3. **Jobs Únicos**: Cantidad de procesos diferentes
4. **Duración Promedio**: Tiempo medio de ejecución en minutos

## 🎨 Personalización

### Colores del Dashboard

Los colores principales están definidos en el CSS:
- **Primary**: `#319795` (Teal)
- **Secondary**: `#2c7a7b` (Dark Teal)
- **Success**: `#48bb78` (Green)
- **Error**: `#f56565` (Red)
- **Warning**: `#ed8936` (Orange)

### Modificar Número de Registros Sintéticos

En `generate_synthetic_data.py`, línea ~200:
```python
jobs_data = generate_synthetic_data(num_records=2000, days_back=90)
```

Cambiar `num_records` y `days_back` según necesites.

## 🔧 Requisitos

### Para el Dashboard (HTML)
- Navegador web moderno (Chrome, Firefox, Safari, Edge)
- Conexión a internet (para cargar Chart.js desde CDN)

### Para los Scripts Python
```bash
pip3 install openpyxl
```

## 📱 Responsive Design

El dashboard está optimizado para:
- 🖥️ Desktop (1920px+)
- 💻 Laptop (1366px - 1920px)
- 📱 Tablet (768px - 1366px)
- 📱 Mobile (< 768px)

## 🔄 Actualización de Datos

Para actualizar los datos:

1. Ejecutar el script de generación/extracción
2. Hacer clic en el botón "↻ Actualizar" en cualquier pestaña
3. O recargar la página (F5)

## 📤 Exportación de Datos

Cada tabla incluye un botón "📥 Exportar CSV" que permite descargar los datos en formato CSV para análisis adicional en Excel u otras herramientas.

## 🎓 Basado en

Este dashboard está inspirado en el diseño y funcionalidad del **AWS Bedrock Usage Dashboard**, manteniendo:
- Estilo visual moderno y limpio
- Gradientes y efectos de glassmorphism
- Navegación por pestañas
- Tarjetas con hover effects
- Paleta de colores profesional

## 📝 Notas

- Los datos sintéticos incluyen distribuciones realistas de:
  - 85% de ejecuciones exitosas
  - 10% de errores
  - 3% de cancelaciones
  - 2% de abortos
  
- Las duraciones varían según el tipo de job (de 1 a 120 minutos)
- Los registros procesados varían según el tipo de job (de 90 a 100,000)

## 🐛 Troubleshooting

### El dashboard no carga datos
- **Solución**: Usa siempre `python3 start_dashboard.py` para iniciar el dashboard
- No abras el archivo HTML directamente (problemas de CORS)
- Verificar que el archivo JSON existe en el mismo directorio
- Abrir la consola del navegador (F12) para ver errores

### Los gráficos no se muestran
- Verificar conexión a internet (Chart.js se carga desde CDN)
- Verificar que JavaScript está habilitado en el navegador

### Error al generar datos sintéticos
- Verificar que Python 3 está instalado
- Instalar dependencias: `pip3 install openpyxl`

## 📧 Soporte

Para preguntas o problemas, revisar:
1. La consola del navegador (F12)
2. Los logs de Python al ejecutar los scripts
3. Este archivo README

---

**Versión**: 1.0  
**Fecha**: Noviembre 2025  
**Autor**: Dashboard de Procesos Batch
