📁 EXPORTS DIRECTORY
===================

This directory stores cleaned and exported datasets.

🔄 AUTO-NAMING FORMAT:
original_filename_cleaned_YYYYMMDD_HHMMSS.format
Examples:
• customers_cleaned_20251227_143022.csv
• sales_processed_20251227_150045.xlsx
• products_cleaned_20251227_161512.json

📋 SUPPORTED EXPORT FORMATS:
• CSV (.csv) - Comma-separated values (Recommended)
• Excel (.xlsx) - Microsoft Excel format  
• JSON (.json) - JavaScript Object Notation

🎯 BEST PRACTICES:
1. ALWAYS keep original files in sample_data/ folder
2. Review cleaned data before using in production
3. Use descriptive names for different cleaning stages
4. Export at each major cleaning step for version control

🔧 EXPORTING DATA - STEP BY STEP:
1. Load your data file (File Upload tab)
2. Perform cleaning operations (Operations tab)
3. Preview cleaned data (Data Preview tab)
4. Click "Export Cleaned Data" button
5. Choose format (CSV, Excel, or JSON)
6. File automatically saves to this folder

💡 PRO TIPS:
• CSV is fastest and most compatible
• Excel preserves formatting and formulas
• JSON is best for web applications
• Always include timestamp in filename
• Keep exports organized by date

⚠️ IMPORTANT:
• Exported files are NOT automatically deleted
• Clean up old exports periodically
• Always verify exported data matches expectations
• Back up important exports to another location

📁 FILE ORGANIZATION:
Consider creating subfolders for:
• Monthly exports (exports/2025-01/)
• Project-specific exports (exports/project-alpha/)
• Client-specific exports (exports/client-xyz/)
• Testing exports (exports/test-runs/)