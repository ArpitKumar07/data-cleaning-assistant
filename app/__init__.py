"""
Data Cleaning Assistant Pro - Professional Data Cleaning Application
"""

__version__ = "1.0.0"
__author__ = "CSM216 Python Project Team"
__description__ = "Advanced data cleaning and analysis tool with modern GUI"

# Export main classes for easy import
from .data_processor import DataProcessor
from .file_handler import FileHandler
from .report_generator import ReportGenerator
from .gui import DataCleaningApp
from .utils import get_file_info, generate_report_id

__all__ = [
    'DataProcessor',
    'FileHandler', 
    'ReportGenerator',
    'DataCleaningApp',
    'get_file_info',
    'generate_report_id'
]