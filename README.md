<!-- Header with colorful badges -->
<div align="center">

# 🚀 Data Cleaning Assistant Pro

### ✨ *Professional Data Cleaning & Analysis Tool*

![Python Version](https://img.shields.io/badge/python-3.9%2B-blue)
![Pandas](https://img.shields.io/badge/pandas-2.1.3-green)
![License](https://img.shields.io/badge/license-Educational-purple)
![Status](https://img.shields.io/badge/status-production%20ready-brightgreen)
![Windows](https://img.shields.io/badge/platform-windows%2010%2B-0078d6)
![GUI](https://img.shields.io/badge/GUI-ttkbootstrap-orange)

*A comprehensive desktop application for data cleaning, analysis, and visualization built with Python and Tkinter*

</div>

---

## 📋 **Table of Contents**
- [✨ Features](#-features)
- [💻 System Requirements](#-system-requirements)
- [🚀 Quick Start](#-quick-start)
- [🏗️ Project Structure](#️-project-structure)
- [🎯 Usage Guide](#-usage-guide)
- [🧪 Testing](#-testing)
- [📊 Sample Data](#-sample-data)
- [🔧 Troubleshooting](#-troubleshooting)
- [📜 Version History](#-version-history)
- [📄 License](#-license)
- [👨‍💻 Developer](#-developer)

---

## ✨ **Features**

### 📊 **Data Analysis**
| Feature | Description | Icon |
|---------|-------------|------|
| **Missing Values Detection** | Automatically identifies and quantifies missing data | 🔍 |
| **Unique Values Analysis** | Analyzes uniqueness and frequency of column values | 🔢 |
| **Data Type Distribution** | Visualizes distribution of data types across columns | 📁 |
| **Statistical Summary** | Computes mean, median, std, min, max, and outliers | 📈 |
| **Data Quality Scoring** | Generates A-F quality grades with detailed breakdown | 🏆 |

### 🧹 **Cleaning Operations**
| Operation | Methods Available | Icon |
|-----------|-------------------|------|
| **Missing Value Handling** | Mean, Median, Mode, Forward/Backward Fill, Custom | 🧼 |
| **Duplicate Removal** | Keep First/Last, Remove All, Custom Subset | 🗑️ |
| **Outlier Detection** | IQR, Z-Score, MAD methods | 📊 |
| **Text Standardization** | Case conversion, whitespace cleanup, trimming | 🔠 |
| **Data Type Conversion** | Numeric, Datetime, Categorical, String | 🔧 |

### 🎨 **User Interface**
- **Modern Dark/Light Themes** 🌙☀️ (ttkbootstrap)
- **Responsive Layout** with resizable panels ↔️
- **Tabbed Interface** for organized workflow 📑
- **Real-time Data Preview** with scrollable table 👁️
- **Interactive Visualizations** 📊

### 📁 **File Support**
| Format | Read | Write | Icon |
|--------|------|-------|------|
| CSV | ✅ | ✅ | 📄 |
| Excel (.xlsx, .xls) | ✅ | ✅ | 📊 |
| JSON | ✅ | ✅ | 📋 |
| Multiple Sheets | ✅ | ✅ | 📚 |

---

## 💻 **System Requirements**

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **OS** | Windows 10 | Windows 11 |
| **Python** | 3.9+ | 3.11+ |
| **RAM** | 4 GB | 8 GB+ |
| **Storage** | 100 MB free | 500 MB free |
| **Screen** | 1366x768 | 1920x1080+ |

---

## 🚀 **Quick Start**

### **Windows Users (Recommended):**
1. **Double-click `setup.bat`** to automatically install all dependencies
2. **Run the application:**
   ```bash
   python main.py


Manual Setup:
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the application
python main.py


First Time Setup:
# Run the setup script (Windows)
setup.bat

# Or manually:
pip install pandas numpy ttkbootstrap matplotlib seaborn openpyxl pillow reportlab
python main.py


data-cleaning-assistant-pro/
├── 📁 app/                          # Core application modules
│   ├── __init__.py                 # Package initialization
│   ├── data_processor.py           🧠 Advanced data cleaning algorithms
│   ├── file_handler.py             📁 Multi-format file I/O operations
│   ├── report_generator.py         📋 Professional reporting system
│   └── utils.py                    ⚙️ Utility functions
│
├── 📁 config/                      # Configuration
│   └── settings.py                 ⚙️ App settings & constants
│
├── 📁 sample_data/                 # Example datasets
│   ├── customers.csv               👥 Customer database (15 records)
│   ├── products.csv                📦 Product catalog (7 records)
│   └── sales.csv                   💰 Sales transactions (7 records)
│
├── 📁 tests/                       # Unit tests
│   ├── test_data_processor.py      🧪 Data processor tests
│   └── test_file_handler.py        🧪 File handler tests
│
├── 📁 reports/                     # Generated reports
│   └── README.txt                  📖 Reports guide
│
├── 📁 exports/                     # Cleaned data exports
│   └── README.txt                  📖 Exports guide
│
├── 📁 logs/                        # Application logs
│   └── app.log                     📝 Runtime logs
│
├── 📁 styles/                      # UI themes
│   └── theme.json                  🎨 Theme configurations
│
├── main.py                         🚀 Main application (ttkbootstrap GUI)
├── README.md                       📖 This documentation
├── requirements.txt                📦 Dependencies list
├── setup.bat                       ⚡ Windows setup script
└── .gitignore                      🔒 Git ignore rules


🎯 Usage Guide
Step 1: Load Data
Click "Browse CSV Files" or "Browse Excel Files"

Select a file from sample_data/ folder

Data preview appears automatically

Step 2: Analyze Data
Go to "Statistics & Charts" tab

View data quality score, missing values, statistics

Check column details and data types

Step 3: Clean Data
Go to "Operations" tab

Choose cleaning operations:

Remove duplicates

Handle missing values

Standardize text formats

Change data types

Filter data

Step 4: Export Results
Click "Export Cleaned Data"

Choose format (CSV, Excel, JSON)

File saves to exports/ folder automatically

Step 5: Generate Reports
Click "Generate Summary Report"

Reports save to reports/ folder

Includes data quality assessment and cleaning history



🧪 Testing
Run unit tests to verify functionality:
# Test data processing
python -m pytest tests/test_data_processor.py -v

# Test file handling
python -m pytest tests/test_file_handler.py -v

# Run all tests
python -m pytest tests/ -v

🔧 Troubleshooting
Issue	Solution
"Module not found" error	Run setup.bat or pip install -r requirements.txt
GUI not opening	Ensure Python 3.9+ and tkinter are installed
File loading errors	Check file format (CSV/Excel) and encoding
Slow performance	Reduce dataset size or increase rows per page
Theme not changing	Application restart may be required
Missing ttkbootstrap	Install manually: pip install ttkbootstrap



📜 Version History
Version	Date	Changes
v2.0.0	Dec 2025	Complete rewrite with ttkbootstrap GUI
v1.0.0	Dec 2025	Initial release with all core features
v0.9.0	Nov 2025	Beta testing with basic cleaning operations
v0.5.0	Oct 2025	Initial prototype with basic GUI



📄 License
This project is licensed under the Educational Project License for CSM216 Python Programming course. See LICENSE-EDUCATIONAL.txt for details.

Permissions granted:

Use for educational purposes

Study and modify source code

Share with course instructors and classmates

Submit as part of course requirements


👨‍💻 Developer
Course: CSM216 - Python Programming Project
Project: Data Cleaning Assistant Pro
Academic Year: 2025-2026

Features Developed:

Modular architecture with separate processing modules

Professional GUI with multiple themes

Comprehensive data analysis and cleaning

Automated reporting and logging

Unit testing and documentation

Technologies Used:

Python 3.9+

Pandas & NumPy for data processing

ttkbootstrap for modern GUI

Matplotlib & Seaborn for visualizations

ReportLab for PDF generation

<div align="center">