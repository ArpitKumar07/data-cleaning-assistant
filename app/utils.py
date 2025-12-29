"""
Utility functions for the Data Cleaning Assistant
"""
import pandas as pd
import numpy as np
from datetime import datetime
import json
import hashlib
from pathlib import Path

def get_file_info(filepath):
    """Get basic information about a file"""
    path = Path(filepath)
    if not path.exists():
        return {'error': 'File does not exist'}
    
    stat = path.stat()
    return {
        'name': path.name,
        'size': f"{stat.st_size / 1024:.2f} KB",
        'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
        'modified': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
        'path': str(path.parent)
    }

def generate_report_id():
    """Generate a unique ID for reports"""
    return datetime.now().strftime("%Y%m%d_%H%M%S")

def validate_csv(filepath):
    """Basic CSV validation"""
    try:
        df = pd.read_csv(filepath, nrows=5)
        return True, f"Valid CSV with {len(df.columns)} columns"
    except Exception as e:
        return False, str(e)

def calculate_memory_usage(df):
    """Calculate memory usage of DataFrame"""
    try:
        memory_bytes = df.memory_usage(deep=True).sum()
        units = ['B', 'KB', 'MB', 'GB']
        unit_index = 0
        while memory_bytes > 1024 and unit_index < len(units) - 1:
            memory_bytes /= 1024
            unit_index += 1
        return f"{memory_bytes:.2f} {units[unit_index]}"
    except:
        return "Unknown"

def save_config(config_dict, filename='config.json'):
    """Save configuration to JSON file"""
    try:
        with open(filename, 'w') as f:
            json.dump(config_dict, f, indent=4)
        return True
    except:
        return False

def load_config(filename='config.json'):
    """Load configuration from JSON file"""
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def format_number(number):
    """Format number with commas for thousands"""
    try:
        return f"{number:,}"
    except:
        return str(number)

def safe_divide(numerator, denominator):
    """Safe division that handles zero denominator"""
    try:
        return numerator / denominator if denominator != 0 else 0
    except:
        return 0