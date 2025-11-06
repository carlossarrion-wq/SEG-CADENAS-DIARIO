#!/usr/bin/env python3
"""
Script para extraer datos de ejecución de jobs desde un archivo Excel.
Procesa la pestaña 'Ejecución diaria' y genera un archivo CSV estructurado.
"""

import pandas as pd
import sys
from datetime import datetime
import re

def parse_datetime_value(value):
    """
    Convierte valores de fecha/hora del Excel a string legible.
    """
    if pd.isna(value) or value == 'Invalid Date':
        return None
    
    if isinstance(value, pd.Timestamp):
        return value.strftime('%Y-%m-%d %H:%M:%S')
    
    if isinstance(value, str):
        return value
    
    return str(value)

def calculate_duration_from_timestamps(start_dt, end_dt):
    """
    Calcula la duración en formato HH:MM:SS a partir de timestamps de inicio y fin.
    
    Args:
        start_dt: Timestamp de inicio
        end_dt: Timestamp de fin
    
    Returns:
        String en formato HH:MM:SS o None si no se puede calcular
    """
    if pd.isna(start_dt) or pd.isna(end_dt):
        return None
    
    try:
        # Convertir a Timestamp si no lo son
        if isinstance(start_dt, str):
            start_dt = pd.Timestamp(start_dt)
        if isinstance(end_dt, str):
            end_dt = pd.Timestamp(end_dt)
        
        # Calcular diferencia
        delta = end_dt - start_dt
        
        # Convertir a segundos totales
        total_seconds = int(delta.total_seconds())
        
        # Si es negativo o cero, retornar None
        if total_seconds <= 0:
            return None
        
        # Calcular horas, minutos y segundos
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        # Formatear como HH:MM:SS
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    except Exception as e:
        return None

def extract_numeric_value(value):
    """
    Extrae valor numérico, manejando fórmulas y diferentes tipos.
    Convierte valores 0 a None (vacío).
    """
    if pd.isna(value):
        return None
    
    # Si es un número directo
    if isinstance(value, (int, float)):
        # Convertir 0 a None
        return value if value != 0 else None
    
    # Si es string, intentar convertir
    if isinstance(value, str):
        # Limpiar y convertir
        try:
            num_value = float(value.replace(',', ''))
            # Convertir 0 a None
            return num_value if num_value != 0 else None
        except:
            return None
    
    return None

def extract_job_data(excel_file, output_file='job_execution_data.csv'):
    """
    Extrae datos de jobs desde el archivo Excel y los guarda en CSV.
    
    Args:
        excel_file: Ruta al archivo Excel
        output_file: Ruta del archivo CSV de salida
    """
    print(f"Leyendo archivo: {excel_file}")
    
    # Leer la pestaña 'Ejecución diaria'
    try:
        df = pd.read_excel(excel_file, sheet_name='Ejecución diaria', header=None)
    except Exception as e:
        print(f"Error al leer el archivo: {e}")
        return False
    
    print(f"Dimensiones del DataFrame: {df.shape}")
    
    jobs_data = []
    current_module = None
    
    # Módulos válidos que indican secciones
    section_headers = ['ATR + CÁLCULO', 'FACTURACIÓN + MUESTREO', 'REPORTING FACTURACIÓN', 
                       'COBROS', 'ATR  - Curvas', 'ATR ONLINE']
    
    # Iterar por las filas para extraer datos
    for idx, row in df.iterrows():
        # Saltar las primeras filas de encabezado
        if idx < 2:
            continue
        
        # Columna 1 (índice 1) puede contener el módulo o ser parte de una sección
        col1_value = row[1]
        col2_value = row[2]  # Nombre del job
        
        # Detectar si es un encabezado de sección
        if pd.notna(col1_value) and col1_value in section_headers:
            current_module = col1_value
            continue
        
        # Detectar si es una fila de encabezado de columnas (contiene "Nombre Job")
        if pd.notna(col2_value) and col2_value == 'Nombre Job':
            continue
        
        # Si tenemos un módulo actual y un nombre de job válido, extraer datos
        if current_module and pd.notna(col2_value) and col2_value != 'Nombre Job':
            # Extraer todos los campos según las columnas
            job_name = col2_value
            
            # Fechas y horas
            dia_inicio = parse_datetime_value(row[4])
            hora_inicio = parse_datetime_value(row[5])
            dia_fin = parse_datetime_value(row[6])
            hora_fin = parse_datetime_value(row[7])
            
            # Columnas 8 y 9 parecen tener fechas/horas adicionales (timestamps completos)
            fecha_hora_inicio_alt = parse_datetime_value(row[8])
            fecha_hora_fin_alt = parse_datetime_value(row[9])
            
            # Usar los timestamps completos si están disponibles, sino usar dia+hora
            fecha_hora_inicio_final = fecha_hora_inicio_alt if fecha_hora_inicio_alt else dia_inicio
            fecha_hora_fin_final = fecha_hora_fin_alt if fecha_hora_fin_alt else dia_fin
            
            # Calcular duración desde los timestamps
            duracion_hhmmss = calculate_duration_from_timestamps(fecha_hora_inicio_final, fecha_hora_fin_final)
            
            # Extraer paralelismo (columna 10), volumen (columna 11) y ratio (columna 12)
            paralelismo = extract_numeric_value(row[10])
            volumen = extract_numeric_value(row[11])
            ratio = extract_numeric_value(row[12])
            
            # Crear registro
            job_record = {
                'modulo': current_module,
                'nombre_job': job_name,
                'duracion_hhmmss': duracion_hhmmss,
                'dia_inicio': dia_inicio,
                'hora_inicio': hora_inicio,
                'dia_fin': dia_fin,
                'hora_fin': hora_fin,
                'fecha_hora_inicio': fecha_hora_inicio_final,
                'fecha_hora_fin': fecha_hora_fin_final,
                'paralelismo': paralelismo,
                'volumen': volumen,
                'ratio_por_segundo': ratio
            }
            
            jobs_data.append(job_record)
    
    # Crear DataFrame con los datos extraídos
    if jobs_data:
        result_df = pd.DataFrame(jobs_data)
        
        # Guardar a CSV
        result_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"\n✓ Datos extraídos exitosamente!")
        print(f"✓ Total de jobs procesados: {len(jobs_data)}")
        print(f"✓ Archivo generado: {output_file}")
        
        # Mostrar resumen
        print("\n--- RESUMEN POR MÓDULO ---")
        module_summary = result_df.groupby('modulo').size()
        for module, count in module_summary.items():
            print(f"  {module}: {count} jobs")
        
        # Mostrar estadísticas
        print("\n--- ESTADÍSTICAS ---")
        print(f"  Jobs con duración: {result_df['duracion_hhmmss'].notna().sum()}")
        print(f"  Jobs con volumen: {result_df['volumen'].notna().sum()}")
        print(f"  Jobs con ratio: {result_df['ratio_por_segundo'].notna().sum()}")
        
        # Mostrar primeros registros
        print("\n--- PRIMEROS 10 REGISTROS ---")
        pd.set_option('display.max_columns', None)
        pd.set_option('display.width', None)
        pd.set_option('display.max_colwidth', 30)
        print(result_df.head(10).to_string(index=False))
        
        return True
    else:
        print("No se encontraron datos para extraer.")
        return False

def main():
    """Función principal."""
    if len(sys.argv) < 2:
        print("Uso: python3 extract_job_data.py <archivo_excel> [archivo_salida.csv]")
        print("\nEjemplo:")
        print("  python3 extract_job_data.py 'Seg Cadenas diario 20251029 a 20251030.xlsx'")
        sys.exit(1)
    
    excel_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'job_execution_data.csv'
    
    print("=" * 70)
    print("EXTRACTOR DE DATOS DE EJECUCIÓN DE JOBS")
    print("=" * 70)
    
    success = extract_job_data(excel_file, output_file)
    
    if success:
        print("\n" + "=" * 70)
        print("PROCESO COMPLETADO EXITOSAMENTE")
        print("=" * 70)
    else:
        print("\n" + "=" * 70)
        print("PROCESO FINALIZADO CON ERRORES")
        print("=" * 70)
        sys.exit(1)

if __name__ == "__main__":
    main()
