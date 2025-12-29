"""
File handling operations for the Data Cleaning Assistant
"""
import pandas as pd
import numpy as np
from pathlib import Path
import json
import pickle
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

from config import settings

class FileHandler:
    def __init__(self):
        self.supported_formats = {
            '.csv': self._read_csv,
            '.xlsx': self._read_excel,
            '.xls': self._read_excel,
            '.json': self._read_json,
            '.parquet': self._read_parquet
        }
    
    def detect_file_type(self, filepath):
        """Detect file type from extension"""
        return Path(filepath).suffix.lower()
    
    def read_file(self, filepath, **kwargs):
        """Read any supported file format"""
        file_ext = self.detect_file_type(filepath)
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        try:
            return self.supported_formats[file_ext](filepath, **kwargs)
        except Exception as e:
            raise Exception(f"Error reading file {filepath}: {str(e)}")
    
    def _read_csv(self, filepath, **kwargs):
        """Read CSV file with intelligent parsing"""
        # Try to detect delimiter
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                first_line = f.readline()
            
            # Common delimiters
            delimiters = [',', ';', '\t', '|']
            delimiter_counts = {delim: first_line.count(delim) for delim in delimiters}
            
            # Use the delimiter with highest count
            best_delimiter = max(delimiter_counts, key=delimiter_counts.get)
            
            # If no delimiter found, use comma
            if delimiter_counts[best_delimiter] == 0:
                best_delimiter = ','
            
            # Read with detected delimiter
            return pd.read_csv(filepath, delimiter=best_delimiter, **kwargs)
            
        except:
            # Fallback to default reading
            return pd.read_csv(filepath, **kwargs)
    
    def _read_excel(self, filepath, **kwargs):
        """Read Excel file"""
        # Get sheet names
        xl = pd.ExcelFile(filepath)
        
        # If multiple sheets, read first one
        if len(xl.sheet_names) > 1:
            print(f"Multiple sheets found: {xl.sheet_names}")
            print(f"Reading first sheet: {xl.sheet_names[0]}")
        
        return pd.read_excel(filepath, sheet_name=0, **kwargs)
    
    def _read_json(self, filepath, **kwargs):
        """Read JSON file"""
        return pd.read_json(filepath, **kwargs)
    
    def _read_parquet(self, filepath, **kwargs):
        """Read Parquet file"""
        return pd.read_parquet(filepath, **kwargs)
    
    def save_file(self, df, filepath, **kwargs):
        """Save DataFrame to file"""
        file_ext = self.detect_file_type(filepath)
        
        if file_ext == '.csv':
            df.to_csv(filepath, index=False, **kwargs)
        elif file_ext in ['.xlsx', '.xls']:
            df.to_excel(filepath, index=False, **kwargs)
        elif file_ext == '.json':
            df.to_json(filepath, orient='records', **kwargs)
        elif file_ext == '.parquet':
            df.to_parquet(filepath, **kwargs)
        else:
            raise ValueError(f"Unsupported output format: {file_ext}")
        
        return True
    
    def get_file_metadata(self, filepath):
        """Get metadata about the file"""
        path = Path(filepath)
        stat = path.stat()
        
        return {
            'filename': path.name,
            'extension': path.suffix,
            'size_bytes': stat.st_size,
            'size_human': self._bytes_to_human(stat.st_size),
            'created': datetime.fromtimestamp(stat.st_ctime),
            'modified': datetime.fromtimestamp(stat.st_mtime),
            'path': str(path.absolute())
        }
    
    def _bytes_to_human(self, bytes):
        """Convert bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} PB"
    
    def validate_dataframe(self, df):
        """Validate DataFrame structure"""
        validation = {
            'is_valid': True,
            'rows': len(df),
            'columns': len(df.columns),
            'total_cells': len(df) * len(df.columns),
            'duplicate_rows': df.duplicated().sum(),
            'issues': []
        }
        
        # Check for empty DataFrame
        if len(df) == 0:
            validation['is_valid'] = False
            validation['issues'].append("DataFrame is empty")
        
        # Check for empty column names
        empty_cols = [col for col in df.columns if str(col).strip() == '']
        if empty_cols:
            validation['is_valid'] = False
            validation['issues'].append(f"Empty column names found: {len(empty_cols)}")
        
        return validation