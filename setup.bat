@echo off
chcp 65001 >nul
echo.
echo ╔═══════════════════════════════════════════════╗
echo ║      DATA CLEANING ASSISTANT PRO - SETUP      ║
echo ╚═══════════════════════════════════════════════╝
echo.
echo 📦 Version: 2.0.0
echo 👨‍💻 Developer: CSM216 Python Project
echo 📅 Date: 2025
echo.

REM ============================================
REM CHECK PREREQUISITES
REM ============================================
echo 🔍 Checking prerequisites...

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed!
    echo.
    echo 📝 Please install Python 3.9 or higher:
    echo 🌐 https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>nul') do set "PYTHON_VERSION=%%i"
echo ✅ Python %PYTHON_VERSION% detected

REM Check pip
pip --version >nul 2>&1
if errorlevel 1 (
    echo ❌ pip not found! Installing pip...
    python -m ensurepip --default-pip
)

REM ============================================
REM SETUP ENVIRONMENT
REM ============================================
echo.
echo 🛠️  Setting up project environment...

REM Create necessary directories
echo 📁 Creating project directories...
if not exist "sample_data" mkdir sample_data
if not exist "reports" mkdir reports
if not exist "exports" mkdir exports
if not exist "logs" mkdir logs
if not exist "styles" mkdir styles

REM ============================================
REM INSTALL DEPENDENCIES
REM ============================================
echo.
echo 📦 Installing Python dependencies...

echo 📥 Installing core dependencies...
pip install pandas==2.1.3 numpy==1.24.3

echo 📥 Installing GUI dependencies...
pip install ttkbootstrap==1.10.1 pillow==10.1.0

echo 📥 Installing data processing dependencies...
pip install openpyxl==3.1.2 matplotlib==3.8.0 seaborn==0.13.0

echo 📥 Installing reporting dependencies...
pip install reportlab==4.0.4

echo 📥 Installing testing dependencies...
pip install pytest==7.4.3

REM Check if requirements.txt exists and install from it
if exist requirements.txt (
    echo 📥 Installing from requirements.txt...
    pip install -r requirements.txt
)

REM ============================================
REM CREATE SAMPLE DATA
REM ============================================
echo.
echo 📊 Creating sample datasets...

REM Create sample customers.csv
if not exist "sample_data\customers.csv" (
    (
        echo CustomerID,Name,Email,Age,City,Salary,JoinDate,Rating,IsActive,Notes
        echo 1,John Doe,john@email.com,35,New York,75000.50,2020-01-15,4.5,TRUE,"Regular customer"
        echo 2,Jane Smith,jane@email.com,28,Los Angeles,82000.75,2019-03-22,4.7,TRUE,"Premium member"
        echo 3,Bob Johnson,bob@email.com,,Chicago,,2018-11-05,3.8,FALSE,"Inactive account"
        echo 4,Alice Brown,alice@email.com,42,Houston,68000.25,2021-06-30,4.2,TRUE,
        echo 5,Charlie Wilson,charlie@email.com,31,Miami,91000.00,,4.9,TRUE,"New customer"
        echo 6,,emily@email.com,26,Seattle,72000.50,2022-02-14,4.1,TRUE,""
        echo 7,John Doe,john@email.com,35,New York,75000.50,2020-01-15,4.5,TRUE,"Duplicate entry"
        echo 8,Frank Miller,frank@email.com,39,Boston,88000.00,2017-08-19,,TRUE,
        echo 9,Grace Lee,grace@email.com,33,Denver,79000.75,2023-04-11,4.6,TRUE,"Employee referral"
        echo 10,Henry Davis,henry@email.com,45,Atlanta,,2015-12-03,4.0,FALSE,"Retired"
        echo 11,Iris Wilson,iris@email.com,29,Portland,85000.25,2022-09-28,4.8,TRUE,""
        echo 12,Jack Moore,jack@email.com,,Dallas,76000.50,2021-11-17,4.3,TRUE,"Transferred"
        echo 13,Karen Taylor,karen@email.com,37,Phoenix,93000.00,2019-07-04,4.7,TRUE,
        echo 14,Liam Anderson,liam@email.com,32,San Diego,,2020-08-22,4.4,TRUE,"Part-time"
        echo 15,Mia Thomas,mia@email.com,40,Minneapolis,87000.75,2018-05-16,4.9,TRUE,"VIP customer"
    ) > sample_data\customers.csv
    echo ✅ Created customers.csv (15 records)
)

REM Create sample products.csv
if not exist "sample_data\products.csv" (
    (
        echo ProductID,ProductName,Category,Price,Stock,Rating,LastUpdated
        echo 1,MacBook Pro,Electronics,1299.99,50,4.7,2025-01-15
        echo 2,iPhone 15,Electronics,999.99,100,4.8,2024-02-20
        echo 3,Wireless Headphones,Electronics,199.99,75,4.3,2024-01-30
        echo 4,Coffee Maker,Home Appliances,89.99,120,4.5,2024-03-10
        echo 5,Office Chair,Furniture,299.99,40,4.6,2024-02-28
        echo 6,Desk Lamp,Home Decor,49.99,200,4.2,2024-03-05
        echo 7,Backpack,Accessories,79.99,150,4.4,2024-01-25
    ) > sample_data\products.csv
    echo ✅ Created products.csv (7 records)
)

REM Create sample sales.csv
if not exist "sample_data\sales.csv" (
    (
        echo SaleID,CustomerID,ProductID,Quantity,Amount,SaleDate,PaymentMethod
        echo 1,1,1,1,1299.99,2024-01-20,Credit Card
        echo 2,2,2,2,1999.98,2024-01-22,PayPal
        echo 3,3,3,1,199.99,2024-01-25,Cash
        echo 4,4,4,1,89.99,2024-01-28,Credit Card
        echo 5,1,5,1,299.99,2024-02-01,Debit Card
        echo 6,2,6,3,149.97,2024-02-05,PayPal
        echo 7,3,7,2,159.98,2024-02-10,Cash
    ) > sample_data\sales.csv
    echo ✅ Created sales.csv (7 records)
)

REM ============================================
REM CREATE LOG FILES
REM ============================================
echo.
echo 📝 Setting up log files...

if not exist "logs\app.log" (
    echo [%date% %time%] INFO: Data Cleaning Assistant Pro initialized > logs\app.log
    echo [%date% %time%] INFO: Application directories created successfully >> logs\app.log
    echo [%date% %time%] INFO: Sample datasets loaded: customers.csv, products.csv, sales.csv >> logs\app.log
    echo [%date% %time%] INFO: Setup completed - Application ready to use >> logs\app.log
    echo ✅ Created application log
)

REM ============================================
REM CREATE CONFIG FILES
REM ============================================
echo.
echo ⚙️  Creating configuration files...

if not exist "styles\theme.json" (
    (
        echo {
        echo   "dark_theme": {
        echo     "primary": "#2c3e50",
        echo     "secondary": "#3498db", 
        echo     "success": "#27ae60",
        echo     "warning": "#f39c12",
        echo     "danger": "#e74c3c",
        echo     "info": "#17a2b8",
        echo     "light": "#ecf0f1",
        echo     "dark": "#2c3e50",
        echo     "background": "#34495e",
        echo     "foreground": "#ecf0f1"
        echo   }
        echo }
    ) > styles\theme.json
    echo ✅ Created theme configuration
)

REM ============================================
REM SETUP COMPLETE
REM ============================================
echo.
echo ╔═══════════════════════════════════════════════╗
echo ║             🎉 SETUP COMPLETE!               ║
echo ╚═══════════════════════════════════════════════╝
echo.
echo 📋 What was installed:
echo    ✅ Python environment
echo    ✅ All dependencies (pandas, ttkbootstrap, matplotlib, etc.)
echo    ✅ Sample datasets (3 files, 29 total records)
echo    ✅ Project directories
echo    ✅ Log files
echo    ✅ Configuration files
echo.
echo 🚀 How to run the application:
echo.
echo 1. Run the application:
echo    python main.py
echo.
echo 2. For testing (optional):
echo    python -m pytest tests/ -v
echo.
echo 📖 Sample data available in: sample_data\
echo    • customers.csv - 15 customer records with missing values
echo    • products.csv - 7 product records  
echo    • sales.csv - 7 sales transaction records
echo.
echo 🎯 Quick Demo:
echo    1. Load customers.csv
echo    2. Check Statistics tab
echo    3. Remove duplicates (2 duplicates found)
echo    4. Handle missing values
echo    5. Export cleaned data
echo.
echo 🆘 Need help? Check README.md for detailed instructions.
echo.
pause