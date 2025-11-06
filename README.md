# Extractor de Datos de Ejecución de Jobs

Sistema para extraer y procesar datos de ejecución de jobs desde archivos Excel y prepararlos para análisis o carga en base de datos RDS.

## 📋 Descripción

Este proyecto procesa la pestaña "Ejecución diaria" de archivos Excel que contienen métricas de jobs ejecutados, extrayendo información estructurada sobre:

- **Módulo**: Categoría del job (ATR + CÁLCULO, FACTURACIÓN + MUESTREO, etc.)
- **Nombre del Job**: Identificador único del job
- **Duración**: Tiempo de ejecución en horas
- **Fechas y Horas**: Inicio y fin de ejecución
- **Paralelismo**: Número de procesos paralelos
- **Volumen**: Cantidad de registros procesados
- **Ratios**: Registros procesados por segundo

## 🚀 Instalación

### Requisitos Previos

- Python 3.8 o superior
- pip3

### Configuración del Entorno

```bash
# Crear entorno virtual
python3 -m venv venv

# Activar entorno virtual
source venv/bin/activate  # En macOS/Linux
# o
venv\Scripts\activate  # En Windows

# Instalar dependencias
pip install pandas openpyxl
```

## 📖 Uso

### Extracción Básica

```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar extracción
python3 extract_job_data.py "Seg Cadenas diario 20251029 a 20251030.xlsx"
```

### Especificar Archivo de Salida

```bash
python3 extract_job_data.py "archivo_entrada.xlsx" "datos_salida.csv"
```

### Salida

El script genera un archivo CSV (`job_execution_data.csv` por defecto) con las siguientes columnas:

| Columna | Descripción | Tipo |
|---------|-------------|------|
| modulo | Módulo/categoría del job | String |
| nombre_job | Nombre identificador del job | String |
| duracion_horas | Duración en horas | Float |
| dia_inicio | Fecha de inicio | Date |
| hora_inicio | Hora de inicio | Time |
| dia_fin | Fecha de fin | Date |
| hora_fin | Hora de fin | Time |
| fecha_hora_inicio | Timestamp completo de inicio | Datetime |
| fecha_hora_fin | Timestamp completo de fin | Datetime |
| paralelismo | Número de procesos paralelos | Integer |
| volumen | Registros procesados | Integer |
| ratio_por_segundo | Registros/segundo | Float |

## 📊 Ejemplo de Salida

```
--- RESUMEN POR MÓDULO ---
  ATR  - Curvas: 6 jobs
  ATR + CÁLCULO: 9 jobs
  ATR ONLINE: 1 jobs
  COBROS: 6 jobs
  FACTURACIÓN + MUESTREO: 2 jobs
  REPORTING FACTURACIÓN: 4 jobs

--- ESTADÍSTICAS ---
  Jobs con duración: 0
  Jobs con volumen: 27
  Jobs con ratio: 23
```

## 🗄️ Próximos Pasos: Integración con RDS

### Fase 2: Carga Diaria a Base de Datos

Para implementar la carga automática a una base de datos RDS (Amazon RDS o similar):

#### 1. Diseño de la Base de Datos

```sql
CREATE TABLE job_executions (
    id SERIAL PRIMARY KEY,
    fecha_carga TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    modulo VARCHAR(100),
    nombre_job VARCHAR(200),
    duracion_horas DECIMAL(10,4),
    dia_inicio DATE,
    hora_inicio TIME,
    dia_fin DATE,
    hora_fin TIME,
    fecha_hora_inicio TIMESTAMP,
    fecha_hora_fin TIMESTAMP,
    paralelismo INTEGER,
    volumen BIGINT,
    ratio_por_segundo DECIMAL(15,4),
    INDEX idx_modulo (modulo),
    INDEX idx_nombre_job (nombre_job),
    INDEX idx_fecha_inicio (fecha_hora_inicio)
);
```

#### 2. Script de Carga a RDS

Se necesitará crear un script adicional (`load_to_rds.py`) que:

- Lea el CSV generado
- Se conecte a la base de datos RDS
- Inserte los registros de forma eficiente
- Maneje duplicados y errores

#### 3. Automatización

Opciones para automatización diaria:

**Opción A: Cron Job (Linux/macOS)**
```bash
# Editar crontab
crontab -e

# Añadir línea para ejecución diaria a las 8:00 AM
0 8 * * * cd /ruta/proyecto && source venv/bin/activate && python3 extract_job_data.py "archivo.xlsx" && python3 load_to_rds.py
```

**Opción B: AWS Lambda + EventBridge**
- Subir archivos Excel a S3
- Lambda procesa el archivo
- Carga datos a RDS
- EventBridge programa ejecución diaria

**Opción C: Scheduled Task (Windows)**
- Usar el Programador de Tareas de Windows
- Configurar ejecución diaria del script

#### 4. Consultas Agregadas Ejemplo

Una vez los datos estén en RDS, se podrán realizar consultas como:

```sql
-- Duración promedio por módulo
SELECT modulo, AVG(duracion_horas) as duracion_promedio
FROM job_executions
GROUP BY modulo;

-- Jobs más lentos del último mes
SELECT nombre_job, MAX(duracion_horas) as max_duracion
FROM job_executions
WHERE fecha_hora_inicio >= NOW() - INTERVAL '30 days'
GROUP BY nombre_job
ORDER BY max_duracion DESC
LIMIT 10;

-- Volumen procesado por día
SELECT DATE(fecha_hora_inicio) as fecha, SUM(volumen) as volumen_total
FROM job_executions
GROUP BY DATE(fecha_hora_inicio)
ORDER BY fecha DESC;

-- Tendencia de rendimiento (ratio) por job
SELECT nombre_job, 
       DATE(fecha_hora_inicio) as fecha,
       AVG(ratio_por_segundo) as ratio_promedio
FROM job_executions
WHERE nombre_job = 'ZFA_CALCULO'
GROUP BY nombre_job, DATE(fecha_hora_inicio)
ORDER BY fecha DESC;
```

## 🔧 Estructura del Proyecto

```
.
├── README.md                          # Este archivo
├── extract_job_data.py                # Script principal de extracción
├── job_execution_data.csv             # Archivo CSV generado
├── venv/                              # Entorno virtual (no incluir en git)
├── Seg Cadenas diario YYYYMMDD.xlsx   # Archivos Excel de entrada
└── .gitignore                         # Archivos a ignorar en git
```

## 📝 Notas Importantes

1. **Formato del Excel**: El script espera que la pestaña "Ejecución diaria" tenga la estructura específica con módulos y jobs organizados en secciones.

2. **Fechas**: El script maneja diferentes formatos de fecha/hora del Excel, incluyendo timestamps y valores serializados.

3. **Valores Nulos**: Los campos sin datos se representan como valores vacíos en el CSV.

4. **Encoding**: El CSV se genera con encoding UTF-8-BOM para compatibilidad con Excel.

## 🐛 Solución de Problemas

### Error: "No module named 'pandas'"
```bash
# Asegúrate de activar el entorno virtual
source venv/bin/activate
pip install pandas openpyxl
```

### Error: "No se encontraron datos para extraer"
- Verifica que el archivo Excel tenga la pestaña "Ejecución diaria"
- Confirma que la estructura del Excel coincide con el formato esperado

### Datos Incompletos
- Revisa que las columnas del Excel estén en el orden correcto
- Verifica que los encabezados de sección estén presentes

## 📧 Contacto

Para preguntas o sugerencias sobre este proyecto, contacta al equipo de desarrollo.

## 📄 Licencia

Uso interno - Todos los derechos reservados
