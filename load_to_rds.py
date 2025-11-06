#!/usr/bin/env python3
"""
Script de ejemplo para cargar datos de jobs a una base de datos RDS.
Este script requiere configuración adicional con credenciales de base de datos.

NOTA: Este es un script de EJEMPLO. Antes de usar en producción:
1. Configurar credenciales de base de datos de forma segura
2. Crear la tabla en la base de datos
3. Ajustar la lógica de manejo de duplicados según necesidades
4. Implementar logging apropiado
5. Añadir manejo de errores robusto
"""

import pandas as pd
import sys
import os
from datetime import datetime

# Descomentar y configurar según el motor de base de datos
# Para PostgreSQL (Amazon RDS PostgreSQL):
# import psycopg2
# from psycopg2.extras import execute_batch

# Para MySQL (Amazon RDS MySQL):
# import mysql.connector

# Para SQL Server (Amazon RDS SQL Server):
# import pyodbc


class RDSLoader:
    """
    Clase para manejar la carga de datos a RDS.
    """
    
    def __init__(self, db_config):
        """
        Inicializa el loader con la configuración de base de datos.
        
        Args:
            db_config: Diccionario con configuración de conexión
                {
                    'host': 'tu-instancia.rds.amazonaws.com',
                    'port': 5432,  # 3306 para MySQL
                    'database': 'nombre_bd',
                    'user': 'usuario',
                    'password': 'contraseña'
                }
        """
        self.db_config = db_config
        self.connection = None
    
    def connect(self):
        """
        Establece conexión con la base de datos.
        """
        try:
            # EJEMPLO PARA POSTGRESQL
            # self.connection = psycopg2.connect(
            #     host=self.db_config['host'],
            #     port=self.db_config['port'],
            #     database=self.db_config['database'],
            #     user=self.db_config['user'],
            #     password=self.db_config['password']
            # )
            
            # EJEMPLO PARA MYSQL
            # self.connection = mysql.connector.connect(
            #     host=self.db_config['host'],
            #     port=self.db_config['port'],
            #     database=self.db_config['database'],
            #     user=self.db_config['user'],
            #     password=self.db_config['password']
            # )
            
            print("✓ Conexión establecida con la base de datos")
            return True
        except Exception as e:
            print(f"✗ Error al conectar con la base de datos: {e}")
            return False
    
    def create_table_if_not_exists(self):
        """
        Crea la tabla si no existe.
        """
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS job_executions (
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
            ratio_por_segundo DECIMAL(15,4)
        );
        
        CREATE INDEX IF NOT EXISTS idx_modulo ON job_executions(modulo);
        CREATE INDEX IF NOT EXISTS idx_nombre_job ON job_executions(nombre_job);
        CREATE INDEX IF NOT EXISTS idx_fecha_inicio ON job_executions(fecha_hora_inicio);
        """
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(create_table_sql)
            self.connection.commit()
            cursor.close()
            print("✓ Tabla verificada/creada correctamente")
            return True
        except Exception as e:
            print(f"✗ Error al crear tabla: {e}")
            return False
    
    def load_csv_data(self, csv_file):
        """
        Carga datos desde un archivo CSV a la base de datos.
        
        Args:
            csv_file: Ruta al archivo CSV
        """
        try:
            # Leer CSV
            df = pd.read_csv(csv_file)
            print(f"✓ CSV leído: {len(df)} registros")
            
            # Preparar datos para inserción
            insert_sql = """
            INSERT INTO job_executions (
                modulo, nombre_job, duracion_horas,
                dia_inicio, hora_inicio, dia_fin, hora_fin,
                fecha_hora_inicio, fecha_hora_fin,
                paralelismo, volumen, ratio_por_segundo
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor = self.connection.cursor()
            
            # Convertir DataFrame a lista de tuplas
            records = []
            for _, row in df.iterrows():
                record = (
                    row['modulo'],
                    row['nombre_job'],
                    row['duracion_horas'] if pd.notna(row['duracion_horas']) else None,
                    row['dia_inicio'] if pd.notna(row['dia_inicio']) else None,
                    row['hora_inicio'] if pd.notna(row['hora_inicio']) else None,
                    row['dia_fin'] if pd.notna(row['dia_fin']) else None,
                    row['hora_fin'] if pd.notna(row['hora_fin']) else None,
                    row['fecha_hora_inicio'] if pd.notna(row['fecha_hora_inicio']) else None,
                    row['fecha_hora_fin'] if pd.notna(row['fecha_hora_fin']) else None,
                    int(row['paralelismo']) if pd.notna(row['paralelismo']) else None,
                    int(row['volumen']) if pd.notna(row['volumen']) else None,
                    row['ratio_por_segundo'] if pd.notna(row['ratio_por_segundo']) else None
                )
                records.append(record)
            
            # Inserción por lotes (más eficiente)
            # execute_batch(cursor, insert_sql, records)
            
            # O inserción individual (más simple pero más lenta)
            for record in records:
                cursor.execute(insert_sql, record)
            
            self.connection.commit()
            cursor.close()
            
            print(f"✓ {len(records)} registros insertados correctamente")
            return True
            
        except Exception as e:
            print(f"✗ Error al cargar datos: {e}")
            if self.connection:
                self.connection.rollback()
            return False
    
    def close(self):
        """
        Cierra la conexión con la base de datos.
        """
        if self.connection:
            self.connection.close()
            print("✓ Conexión cerrada")


def load_config_from_env():
    """
    Carga configuración de base de datos desde variables de entorno.
    
    Variables de entorno requeridas:
    - DB_HOST
    - DB_PORT
    - DB_NAME
    - DB_USER
    - DB_PASSWORD
    """
    config = {
        'host': os.getenv('DB_HOST'),
        'port': int(os.getenv('DB_PORT', 5432)),
        'database': os.getenv('DB_NAME'),
        'user': os.getenv('DB_USER'),
        'password': os.getenv('DB_PASSWORD')
    }
    
    # Validar que todas las variables estén configuradas
    missing = [k for k, v in config.items() if v is None]
    if missing:
        raise ValueError(f"Variables de entorno faltantes: {', '.join(missing)}")
    
    return config


def main():
    """
    Función principal.
    """
    print("=" * 70)
    print("CARGADOR DE DATOS A RDS")
    print("=" * 70)
    print("\n⚠️  NOTA: Este es un script de EJEMPLO")
    print("Requiere configuración adicional antes de usar en producción\n")
    
    if len(sys.argv) < 2:
        print("Uso: python3 load_to_rds.py <archivo_csv>")
        print("\nEjemplo:")
        print("  python3 load_to_rds.py job_execution_data.csv")
        print("\nVariables de entorno requeridas:")
        print("  DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD")
        sys.exit(1)
    
    csv_file = sys.argv[1]
    
    if not os.path.exists(csv_file):
        print(f"✗ Error: El archivo '{csv_file}' no existe")
        sys.exit(1)
    
    try:
        # Cargar configuración
        print("Cargando configuración...")
        db_config = load_config_from_env()
        
        # Crear loader
        loader = RDSLoader(db_config)
        
        # Conectar
        if not loader.connect():
            sys.exit(1)
        
        # Crear tabla si no existe
        if not loader.create_table_if_not_exists():
            loader.close()
            sys.exit(1)
        
        # Cargar datos
        if not loader.load_csv_data(csv_file):
            loader.close()
            sys.exit(1)
        
        # Cerrar conexión
        loader.close()
        
        print("\n" + "=" * 70)
        print("CARGA COMPLETADA EXITOSAMENTE")
        print("=" * 70)
        
    except ValueError as e:
        print(f"\n✗ Error de configuración: {e}")
        print("\nConfigura las variables de entorno antes de ejecutar:")
        print("  export DB_HOST='tu-instancia.rds.amazonaws.com'")
        print("  export DB_PORT='5432'")
        print("  export DB_NAME='nombre_bd'")
        print("  export DB_USER='usuario'")
        print("  export DB_PASSWORD='contraseña'")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
