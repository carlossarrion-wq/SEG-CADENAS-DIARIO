#!/usr/bin/env python3
"""
Script to extract and process batch job data from Excel file
"""

import openpyxl
import json
from datetime import datetime, timedelta
from collections import defaultdict

def parse_date(date_str):
    """Parse date string in DD.MM.YYYY format"""
    if not date_str or date_str == '':
        return None
    try:
        return datetime.strptime(str(date_str), '%d.%m.%Y')
    except:
        return None

def parse_time(time_str):
    """Parse time string in HH:MM:SS format"""
    if not time_str or time_str == '':
        return None
    try:
        return datetime.strptime(str(time_str), '%H:%M:%S').time()
    except:
        return None

def calculate_duration(start_date, start_time, end_date, end_time):
    """Calculate duration in minutes"""
    if not all([start_date, start_time, end_date, end_time]):
        return 0
    
    try:
        start_dt = datetime.combine(start_date, start_time)
        end_dt = datetime.combine(end_date, end_time)
        duration = (end_dt - start_dt).total_seconds() / 60
        return round(duration, 2)
    except:
        return 0

def extract_batch_data(excel_file):
    """Extract batch job data from Excel file"""
    
    print(f"Loading Excel file: {excel_file}")
    wb = openpyxl.load_workbook(excel_file)
    ws = wb.active
    
    # Find header row
    header_row = None
    for idx, row in enumerate(ws.iter_rows(min_row=1, max_row=10), start=1):
        values = [cell.value for cell in row]
        if 'Fecha Ini.' in values or 'Nombre de job' in values:
            header_row = idx
            break
    
    if not header_row:
        print("ERROR: Could not find header row")
        return None
    
    print(f"Header found at row {header_row}")
    
    # Extract data
    jobs_data = []
    for row in ws.iter_rows(min_row=header_row+1, max_row=ws.max_row):
        values = [cell.value for cell in row]
        
        # Skip empty rows
        if not values[0] or values[0] == '':
            continue
        
        fecha_ini = parse_date(values[0])
        job_name = values[1]
        job_number = values[2]
        fecha_inicio = parse_date(values[3])
        hora_inicio = parse_time(values[4])
        fecha_fin = parse_date(values[5])
        hora_fin = parse_time(values[6])
        status = values[7]
        registros = values[8]
        
        # Calculate duration
        duration = calculate_duration(fecha_inicio, hora_inicio, fecha_fin, hora_fin)
        
        job_data = {
            'fecha_ini': fecha_ini.strftime('%Y-%m-%d') if fecha_ini else None,
            'job_name': job_name,
            'job_number': job_number,
            'fecha_inicio': fecha_inicio.strftime('%Y-%m-%d') if fecha_inicio else None,
            'hora_inicio': hora_inicio.strftime('%H:%M:%S') if hora_inicio else None,
            'fecha_fin': fecha_fin.strftime('%Y-%m-%d') if fecha_fin else None,
            'hora_fin': hora_fin.strftime('%H:%M:%S') if hora_fin else None,
            'status': status,
            'registros': registros,
            'duration_minutes': duration
        }
        
        jobs_data.append(job_data)
    
    print(f"Extracted {len(jobs_data)} job records")
    
    return jobs_data

def analyze_batch_data(jobs_data):
    """Analyze batch job data and generate statistics"""
    
    if not jobs_data:
        return None
    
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
    excel_file = 'Jobs_cadena_batch.xlsx'
    
    # Extract data
    jobs_data = extract_batch_data(excel_file)
    
    if not jobs_data:
        print("ERROR: No data extracted")
        return
    
    # Analyze data
    analysis = analyze_batch_data(jobs_data)
    
    # Save to JSON
    output_file = 'batch_jobs_data.json'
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

if __name__ == '__main__':
    main()
