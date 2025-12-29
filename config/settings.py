"""
Configuration settings for Data Cleaning Assistant
"""
import os
from pathlib import Path

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Application paths
DATA_DIR = BASE_DIR / "sample_data"
REPORTS_DIR = BASE_DIR / "reports"
EXPORTS_DIR = BASE_DIR / "exports"
LOGS_DIR = BASE_DIR / "logs"
ASSETS_DIR = BASE_DIR / "assets"
ICONS_DIR = ASSETS_DIR / "icons"
STYLES_DIR = ASSETS_DIR / "styles"

# Ensure directories exist
for directory in [DATA_DIR, REPORTS_DIR, EXPORTS_DIR, LOGS_DIR, ASSETS_DIR, ICONS_DIR, STYLES_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Application settings
APP_NAME = "Data Cleaning Assistant Pro"
APP_VERSION = "1.0.0"
APP_WIDTH = 1200
APP_HEIGHT = 700
APP_THEME = "darkly"  # Options: darkly, litera, cosmo, etc.

# Supported file formats
SUPPORTED_FORMATS = [
    ("CSV Files", "*.csv"),
    ("Excel Files", "*.xlsx *.xls"),
    ("JSON Files", "*.json"),
    ("All Files", "*.*")
]

# Data cleaning options
CLEANING_OPTIONS = {
    "fill_missing": ["Zero", "Mean", "Median", "Mode", "Forward Fill", "Backward Fill", "Custom Value"],
    "outlier_methods": ["IQR", "Z-Score", "MAD"],
    "duplicate_handling": ["Keep First", "Keep Last", "Remove All"]
}

# UI Colors
COLORS = {
    "primary": "#2c3e50",
    "secondary": "#3498db",
    "success": "#27ae60",
    "warning": "#f39c12",
    "danger": "#e74c3c",
    "light": "#ecf0f1",
    "dark": "#2c3e50"
}