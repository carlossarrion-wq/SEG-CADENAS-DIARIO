#!/usr/bin/env python3
"""
Generate synthetic batch job data for dashboard mockup
"""

import json
import random
from datetime import datetime, timedelta

# Job names based on real data patterns
JOB_NAMES = [
    'ZLE_VOLCADO_B7031',
    'ZLE_VOLCADO_B7032',
    'ZLE_VOLCADO_B7033',
    'ZLE_PROCESO_DIARIO',
    'ZLE_BACKUP_INCREMENTAL',
    'ZLE_CONSOLIDACION_DATOS',
    'ZLE_REPORTE_MENSUAL',
    'ZLE_LIMPIEZA_LOGS',
    'ZLE_SINCRONIZACION_BD',
    'ZLE_VALIDACION_DATOS',
    'ZLE_EXPORTACION_SAP',
    'ZLE_IMPORTACION_EXTERNA',
    'ZLE_CALCULO_METRICAS',
    'ZLE_GENERACION_INFORMES',
    'ZLE_ACTUALIZACION_MAESTROS'
]

# Status types with probabilities
STATUS_TYPES = [
    ('F', 0.85),  # Finished successfully - 85%
    ('E', 0.10),  # Error - 10%
    ('C', 0.03),  # Cancelled - 3%
    ('A', 0.02)   # Aborted - 2%
]

def generate_job_number():
    """Generate a random job number"""
    return f"{random.randint(10000000, 99999999)}"

def generate_time():
    """Generate a random time"""
    hour = random.randint(0, 23)
    minute = random.randint(0, 59)
    second = random.randint(0, 59)
    return f"{hour:02d}:{minute:02d}:{second:02d}"

def generate_duration(job_name, status):
    """Generate realistic duration based on job type and status"""
    # Base durations by job type (in minutes)
    base_durations = {
        'ZLE_VOLCADO_B7031': (2, 5),
        'ZLE_VOLCADO_B7032': (30, 60),
        'ZLE_VOLCADO_B7033': (1, 3),
        'ZLE_PROCESO_DIARIO': (45, 90),
        'ZLE_BACKUP_INCREMENTAL': (15, 30),
        'ZLE_CONSOLIDACION_DATOS': (60, 120),
        'ZLE_REPORTE_MENSUAL': (20, 40),
        'ZLE_LIMPIEZA_LOGS': (5, 10),
        'ZLE_SINCRONIZACION_BD': (10, 25),
        'ZLE_VALIDACION_DATOS': (15, 35),
        'ZLE_EXPORTACION_SAP': (25, 50),
        'ZLE_IMPORTACION_EXTERNA': (30, 60),
        'ZLE_CALCULO_METRICAS': (40, 80),
        'ZLE_GENERACION_INFORMES': (20, 45),
        'ZLE_ACTUALIZACION_MAESTROS': (10, 20)
    }
    
    min_dur, max_dur = base_durations.get(job_name, (5, 30))
    
    # Errors typically take less time (job fails early)
    if status in ['E', 'C', 'A']:
        max_dur = min_dur + (max_dur - min_dur) * 0.3
    
    return round(random.uniform(min_dur, max_dur), 2)

def generate_records(job_name, status):
    """Generate number of records processed"""
    if status in ['E', 'C', 'A']:
        # Failed jobs process fewer records
        return random.randint(0, 1000)
    
    # Successful jobs
    base_records = {
        'ZLE_VOLCADO_B7031': (400, 1500),
        'ZLE_VOLCADO_B7032': (30000, 40000),
        'ZLE_VOLCADO_B7033': (90, 150),
        'ZLE_PROCESO_DIARIO': (10000, 25000),
        'ZLE_BACKUP_INCREMENTAL': (5000, 15000),
        'ZLE_CONSOLIDACION_DATOS': (50000, 100000),
        'ZLE_REPORTE_MENSUAL': (2000, 5000),
        'ZLE_LIMPIEZA_LOGS': (1000, 3000),
        'ZLE_SINCRONIZACION_BD': (8000, 20000),
        'ZLE_VALIDACION_DATOS': (15000, 30000),
        'ZLE_EXPORTACION_SAP': (5000, 12000),
        'ZLE_IMPORTACION_EXTERNA': (10000, 25000),
        'ZLE_CALCULO_METRICAS': (20000, 40000),
        'ZLE_GENERACION_INFORMES': (3000, 8000),
        'ZLE_ACTUALIZACION_MAESTROS': (2000, 6000)
    }
    
    min_rec, max_rec = base_records.get(job_name, (1000, 5000))
    return random.randint(min_rec, max_rec)

def select_status():
    """Select status based on probability distribution"""
    rand = random.random()
    cumulative = 0
    for status, prob in STATUS_TYPES:
        cumulative += prob
        if rand <= cumulative:
            return status
    return 'F'

def generate_synthetic_data(num_records=2000, days_back=90):
    """Generate synthetic batch job data"""
    
    print(f"Generating {num_records} synthetic job records over {days_back} days...")
    
    jobs_data = []
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days_back)
    
    # Generate jobs distributed across the date range
    for i in range(num_records):
        # Random date within range
        random_days = random.randint(0, days_back)
        job_date = start_date + timedelta(days=random_days)
        
        # Select random job name
        job_name = random.choice(JOB_NAMES)
        
        # Generate status
        status = select_status()
        
        # Generate times
        start_time = generate_time()
        duration = generate_duration(job_name, status)
        
        # Calculate end time
        start_dt = datetime.strptime(start_time, '%H:%M:%S')
        end_dt = start_dt + timedelta(minutes=duration)
        end_time = end_dt.strftime('%H:%M:%S')
        
        # Handle day overflow
        end_date_job = job_date
        if end_dt.day != start_dt.day:
            end_date_job = job_date + timedelta(days=1)
        
        # Generate records
        records = generate_records(job_name, status)
        
        job_data = {
            'fecha_ini': job_date.strftime('%Y-%m-%d'),
            'job_name': job_name,
            'job_number': generate_job_number(),
            'fecha_inicio': job_date.strftime('%Y-%m-%d'),
            'hora_inicio': start_time,
            'fecha_fin': end_date_job.strftime('%Y-%m-%d'),
            'hora_fin': end_time,
            'status': status,
            'registros': records,
            'duration_minutes': duration
        }
        
        jobs_data.append(job_data)
    
    # Sort by date and time
    jobs_data.sort(key=lambda x: (x['fecha_inicio'], x['hora_inicio']))
    
    print(f"Generated {len(jobs_data)} job records")
    return jobs_data

def analyze_batch_data(jobs_data):
    """Analyze batch job data and generate statistics"""
    
    from collections import defaultdict
    
    # Group by date
    jobs_by_date = defaultdict(list)
    jobs_by_name = defaultdict(list)
    status_counts = defaultdict(int)
    
    for job in jobs_data:
        if job['fecha_inicio']:
            jobs_by_date[job['fecha_inicio']].append(job)
        if job['job_name']:
            jobs_by_name[job['job_name']].append(job)
        if job['status']:
            status_counts[job['status']] += 1
    
    # Calculate statistics
    total_jobs = len(jobs_data)
    unique_job_names = len(jobs_by_name)
    date_range = sorted(jobs_by_date.keys())
    
    # Daily statistics
    daily_stats = []
    for date in sorted(jobs_by_date.keys()):
        jobs = jobs_by_date[date]
        total_duration = sum(j['duration_minutes'] for j in jobs)
        avg_duration = total_duration / len(jobs) if jobs else 0
        
        status_breakdown = defaultdict(int)
        for job in jobs:
            status_breakdown[job['status']] += 1
        
        daily_stats.append({
            'date': date,
            'total_jobs': len(jobs),
            'total_duration': round(total_duration, 2),
            'avg_duration': round(avg_duration, 2),
            'status_breakdown': dict(status_breakdown)
        })
    
    # Job name statistics
    job_name_stats = []
    for job_name in sorted(jobs_by_name.keys()):
        jobs = jobs_by_name[job_name]
        total_duration = sum(j['duration_minutes'] for j in jobs)
        avg_duration = total_duration / len(jobs) if jobs else 0
        
        status_breakdown = defaultdict(int)
        for job in jobs:
            status_breakdown[job['status']] += 1
        
        job_name_stats.append({
            'job_name': job_name,
            'total_executions': len(jobs),
            'total_duration': round(total_duration, 2),
            'avg_duration': round(avg_duration, 2),
            'status_breakdown': dict(status_breakdown)
        })
    
    analysis = {
        'summary': {
            'total_jobs': total_jobs,
            'unique_job_names': unique_job_names,
            'date_range': {
                'start': date_range[0] if date_range else None,
                'end': date_range[-1] if date_range else None
            },
            'status_counts': dict(status_counts)
        },
        'daily_stats': daily_stats,
        'job_name_stats': sorted(job_name_stats, key=lambda x: x['total_executions'], reverse=True)
    }
    
    return analysis

def main():
    # Generate synthetic data
    jobs_data = generate_synthetic_data(num_records=2000, days_back=90)
    
    # Analyze data
    analysis = analyze_batch_data(jobs_data)
    
    # Save to JSON
    output_file = 'batch_jobs_synthetic_data.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump({
            'jobs': jobs_data,
            'analysis': analysis
        }, f, indent=2, ensure_ascii=False)
    
    print(f"\nData saved to {output_file}")
    print(f"\nSummary:")
    print(f"  Total jobs: {analysis['summary']['total_jobs']}")
    print(f"  Unique job names: {analysis['summary']['unique_job_names']}")
    print(f"  Date range: {analysis['summary']['date_range']['start']} to {analysis['summary']['date_range']['end']}")
    print(f"  Status counts: {analysis['summary']['status_counts']}")
    
    # Calculate success rate
    total = analysis['summary']['total_jobs']
    success = analysis['summary']['status_counts'].get('F', 0)
    success_rate = (success / total * 100) if total > 0 else 0
    print(f"  Success rate: {success_rate:.2f}%")

if __name__ == '__main__':
    main()
