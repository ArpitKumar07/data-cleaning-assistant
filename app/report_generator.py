"""
Professional report generation for Data Cleaning Assistant
"""
import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import json

# Optional imports for PDF generation - wrapped in try-except
try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    PDF_SUPPORT = True
except ImportError:
    PDF_SUPPORT = False

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    PLOT_SUPPORT = True
except ImportError:
    PLOT_SUPPORT = False

from config import settings

class ReportGenerator:
    def __init__(self):
        self.report_dir = settings.REPORTS_DIR
        
    def generate_text_report(self, summary, filepath, cleaning_history=None):
        """Generate comprehensive text report"""
        report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_path = self.report_dir / f"report_{report_id}.txt"
        
        report_content = self._create_report_content(summary, filepath, cleaning_history)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        return report_path
    
    def _create_report_content(self, summary, filepath, cleaning_history):
        """Create report content"""
        content = "=" * 70 + "\n"
        content += "DATA CLEANING ASSISTANT - ANALYSIS REPORT\n"
        content += "=" * 70 + "\n\n"
        
        # Header
        content += f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        content += f"Data Source: {Path(filepath).name if filepath else 'Not specified'}\n"
        content += "\n"
        
        # Executive Summary
        content += "1. EXECUTIVE SUMMARY\n"
        content += "-" * 40 + "\n"
        content += self._create_executive_summary(summary)
        content += "\n"
        
        # Data Quality Assessment
        content += "2. DATA QUALITY ASSESSMENT\n"
        content += "-" * 40 + "\n"
        content += self._create_quality_assessment(summary['quality_score'])
        content += "\n"
        
        # Missing Values Analysis
        content += "3. MISSING VALUES ANALYSIS\n"
        content += "-" * 40 + "\n"
        content += self._create_missing_analysis(summary['missing_values'])
        content += "\n"
        
        # Data Type Analysis
        content += "4. DATA TYPE DISTRIBUTION\n"
        content += "-" * 40 + "\n"
        content += self._create_dtype_analysis(summary['data_types'])
        content += "\n"
        
        # Unique Values Analysis
        content += "5. UNIQUE VALUES ANALYSIS\n"
        content += "-" * 40 + "\n"
        content += self._create_unique_analysis(summary['unique_values'])
        content += "\n"
        
        # Statistical Summary
        if 'statistical_summary' in summary and not isinstance(summary['statistical_summary'], dict):
            content += "6. STATISTICAL SUMMARY\n"
            content += "-" * 40 + "\n"
            content += self._create_statistical_summary(summary['statistical_summary'])
            content += "\n"
        
        # Cleaning History
        if cleaning_history:
            content += "7. CLEANING OPERATIONS HISTORY\n"
            content += "-" * 40 + "\n"
            content += self._create_cleaning_history(cleaning_history)
            content += "\n"
        
        # Recommendations
        content += "8. RECOMMENDATIONS\n"
        content += "-" * 40 + "\n"
        content += self._create_recommendations(summary)
        content += "\n"
        
        content += "=" * 70 + "\n"
        content += "END OF REPORT\n"
        content += "=" * 70 + "\n"
        
        return content
    
    def _create_executive_summary(self, summary):
        """Create executive summary section"""
        basic = summary['basic_info']
        missing = summary['missing_values']
        quality = summary['quality_score']
        
        text = f"• Dataset Shape: {basic['shape']}\n"
        text += f"• Total Rows: {basic['rows']:,}\n"
        text += f"• Total Columns: {basic['columns']:,}\n"
        text += f"• Memory Usage: {basic['memory_usage']}\n"
        text += f"• Total Missing Values: {missing['total_missing']:,}\n"
        text += f"• Missing Percentage: {missing['total_missing_percentage']}\n"
        text += f"• Data Quality Score: {quality['score']:.1f}/100 ({quality['grade']})\n"
        
        # Add assessment
        if quality['score'] >= 80:
            text += "• Assessment: Excellent data quality\n"
        elif quality['score'] >= 60:
            text += "• Assessment: Good data quality, minor improvements needed\n"
        else:
            text += "• Assessment: Poor data quality, significant cleaning required\n"
        
        return text
    
    def _create_quality_assessment(self, quality_score):
        """Create quality assessment section"""
        text = f"Overall Score: {quality_score['score']:.1f}/100\n"
        text += f"Grade: {quality_score['grade']}\n\n"
        
        text += "Score Breakdown:\n"
        breakdown = quality_score['breakdown']
        text += f"  • Completeness: {breakdown['completeness']:.1f}/30\n"
        text += f"  • Uniqueness: {breakdown['uniqueness']:.1f}/20\n"
        text += f"  • Consistency: {breakdown['consistency']:.1f}/25\n"
        text += f"  • Validity: {breakdown['validity']:.1f}/25\n"
        
        return text
    
    def _create_missing_analysis(self, missing_info):
        """Create missing values analysis"""
        text = f"Total Missing Values: {missing_info['total_missing']:,}\n"
        text += f"Overall Missing Percentage: {missing_info['total_missing_percentage']}\n\n"
        
        if missing_info['columns_with_missing']:
            text += "Columns with Missing Values:\n"
            for col, info in missing_info['columns_with_missing'].items():
                text += f"  • {col}: {info['count']:,} missing ({info['percentage']})\n"
        else:
            text += "✅ No missing values found in any column.\n"
        
        return text
    
    def _create_dtype_analysis(self, dtype_info):
        """Create data type analysis"""
        if not dtype_info:
            return "No data type information available.\n"
        
        text = "Data Type Distribution:\n"
        total_cols = sum(info['count'] for info in dtype_info.values())
        
        for dtype, info in dtype_info.items():
            percentage = (info['count'] / total_cols) * 100
            text += f"  • {dtype}: {info['count']} columns ({percentage:.1f}%)\n"
            
            if info['columns']:
                sample_cols = info['columns'][:3]
                text += f"    Sample columns: {', '.join(sample_cols)}"
                if len(info['columns']) > 3:
                    text += f" ... and {len(info['columns']) - 3} more"
                text += "\n"
        
        return text
    
    def _create_unique_analysis(self, unique_info):
        """Create unique values analysis"""
        if not unique_info:
            return "No unique values information available.\n"
        
        text = "Unique Values per Column:\n"
        
        for col, info in unique_info.items():
            if info['unique_count'] <= 20:  # Show detailed for columns with few unique values
                text += f"  • {col}: {info['unique_count']} unique values ({info['unique_percentage']})\n"
                if info['sample_values']:
                    samples = [str(v) for v in info['sample_values'][:5]]
                    text += f"    Samples: {', '.join(samples)}\n"
        
        # Identify potential categorical columns
        categorical = [col for col, info in unique_info.items() 
                      if info.get('is_categorical', False) and info['unique_count'] > 1]
        
        if categorical:
            text += f"\nPotential Categorical Columns ({len(categorical)}):\n"
            text += f"  {', '.join(categorical[:10])}"
            if len(categorical) > 10:
                text += f" ... and {len(categorical) - 10} more"
            text += "\n"
        
        return text
    
    def _create_statistical_summary(self, stats_info):
        """Create statistical summary"""
        if not stats_info:
            return "No numeric columns for statistical analysis.\n"
        
        text = "Numeric Columns Statistics:\n"
        
        for col, stats in stats_info.items():
            text += f"\n• {col}:\n"
            text += f"  Mean: {stats['mean']:.2f}\n"
            text += f"  Median: {stats['median']:.2f}\n"
            text += f"  Std Dev: {stats['std']:.2f}\n"
            text += f"  Min: {stats['min']:.2f}\n"
            text += f"  Max: {stats['max']:.2f}\n"
            if 'iqr' in stats:
                text += f"  IQR: {stats['iqr']:.2f}\n"
            if 'outliers' in stats:
                text += f"  Outliers: {stats['outliers']['count']} ({stats['outliers']['percentage']})\n"
        
        return text
    
    def _create_cleaning_history(self, history):
        """Create cleaning history section"""
        if not history:
            return "No cleaning operations performed.\n"
        
        text = f"Total Operations: {len(history)}\n\n"
        
        for i, record in enumerate(history, 1):
            if isinstance(record.get('timestamp'), datetime):
                timestamp = record['timestamp'].strftime('%H:%M:%S')
            else:
                timestamp = "N/A"
            
            operation = record.get('operation', 'Unknown Operation')
            
            text += f"{i}. [{timestamp}] {operation}\n"
            
            if 'details' in record and record['details']:
                details = record['details']
                if isinstance(details, dict):
                    for key, value in details.items():
                        text += f"   • {key}: {value}\n"
                else:
                    text += f"   • {details}\n"
            
            text += "\n"
        
        return text
    
    def _create_recommendations(self, summary):
        """Create recommendations based on analysis"""
        recommendations = []
        
        # Check missing values
        missing = summary['missing_values']
        if missing['total_missing'] > 0:
            rec = f"Address {missing['total_missing']:,} missing values using appropriate imputation methods"
            recommendations.append(rec)
        
        # Check data quality
        quality = summary['quality_score']['score']
        if quality < 70:
            rec = f"Improve data quality (current score: {quality:.1f}/100)"
            recommendations.append(rec)
        
        # Check for potential issues in unique values
        unique_info = summary['unique_values']
        for col, info in unique_info.items():
            if info['unique_count'] == 1:
                rec = f"Column '{col}' has only 1 unique value - consider removing"
                recommendations.append(rec)
        
        # Create recommendation text
        if recommendations:
            text = "Based on the analysis, consider the following:\n\n"
            for i, rec in enumerate(recommendations[:5], 1):  # Limit to 5 recommendations
                text += f"{i}. {rec}\n"
            
            if len(recommendations) > 5:
                text += f"\n... and {len(recommendations) - 5} more recommendations"
        else:
            text = "✅ No major issues detected. Data is in good condition.\n"
        
        return text
    
    def generate_pdf_report(self, summary, filepath, output_path=None):
        """Generate PDF report (advanced feature)"""
        if not PDF_SUPPORT:
            return None
        
        try:
            if output_path is None:
                report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
                output_path = self.report_dir / f"report_{report_id}.pdf"
            
            doc = SimpleDocTemplate(str(output_path), pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title = Paragraph("Data Cleaning Analysis Report", styles['Title'])
            story.append(title)
            story.append(Spacer(1, 12))
            
            # Add sections
            story.append(self._create_pdf_section("Executive Summary", 
                                                 self._create_executive_summary(summary), 
                                                 styles))
            
            story.append(self._create_pdf_section("Data Quality", 
                                                 self._create_quality_assessment(summary['quality_score']), 
                                                 styles))
            
            # Add more sections as needed...
            
            doc.build(story)
            return output_path
            
        except Exception as e:
            print(f"PDF generation failed: {e}")
            return None
    
    def _create_pdf_section(self, title, content, styles):
        """Create a PDF section"""
        section = []
        section.append(Paragraph(title, styles['Heading2']))
        section.append(Spacer(1, 6))
        
        # Clean content for HTML
        clean_content = content.replace('\n', '<br/>').replace('•', '•')
        section.append(Paragraph(clean_content, styles['Normal']))
        section.append(Spacer(1, 12))
        
        return section
    
    def save_analysis_to_json(self, summary, filepath):
        """Save analysis to JSON file for later use"""
        report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_path = self.report_dir / f"analysis_{report_id}.json"
        
        # Prepare data for JSON
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'filename': Path(filepath).name if filepath else None,
            'summary': self._prepare_for_json(summary)
        }
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        return json_path
    
    def _prepare_for_json(self, data):
        """Prepare data for JSON serialization"""
        if isinstance(data, dict):
            return {k: self._prepare_for_json(v) for k, v in data.items()}
        elif isinstance(data, list):
            return [self._prepare_for_json(v) for v in data]
        elif isinstance(data, (np.integer, np.floating)):
            return float(data)
        elif isinstance(data, np.ndarray):
            return data.tolist()
        elif isinstance(data, pd.Timestamp):
            return data.isoformat()
        else:
            return data
    
    def generate_visual_report(self, summary, filepath):
        """Generate visual report with charts (if matplotlib is available)"""
        if not PLOT_SUPPORT:
            return None
        
        try:
            report_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            plot_path = self.report_dir / f"visual_report_{report_id}.png"
            
            # Create a figure with subplots
            fig, axes = plt.subplots(2, 2, figsize=(12, 10))
            fig.suptitle('Data Analysis Visual Report', fontsize=16, fontweight='bold')
            
            # 1. Missing values bar chart
            missing_info = summary['missing_values']
            if missing_info['columns_with_missing']:
                cols = list(missing_info['columns_with_missing'].keys())
                counts = [info['count'] for info in missing_info['columns_with_missing'].values()]
                
                axes[0, 0].bar(cols, counts, color='skyblue')
                axes[0, 0].set_title('Missing Values per Column')
                axes[0, 0].set_xlabel('Columns')
                axes[0, 0].set_ylabel('Missing Count')
                axes[0, 0].tick_params(axis='x', rotation=45)
            
            # 2. Data type distribution pie chart
            dtype_info = summary['data_types']
            if dtype_info:
                labels = list(dtype_info.keys())
                sizes = [info['count'] for info in dtype_info.values()]
                
                axes[0, 1].pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                axes[0, 1].set_title('Data Type Distribution')
            
            # 3. Data quality score gauge
            quality_score = summary['quality_score']['score']
            axes[1, 0].set_xlim(0, 1)
            axes[1, 0].set_ylim(0, 1)
            axes[1, 0].text(0.5, 0.7, f'Data Quality Score', ha='center', fontsize=12)
            axes[1, 0].text(0.5, 0.5, f'{quality_score:.1f}/100', ha='center', fontsize=24, fontweight='bold')
            axes[1, 0].text(0.5, 0.3, f"Grade: {summary['quality_score']['grade']}", ha='center', fontsize=12)
            axes[1, 0].axis('off')
            
            # 4. Basic info table
            basic_info = summary['basic_info']
            table_data = [
                ['Metric', 'Value'],
                ['Rows', f"{basic_info['rows']:,}"],
                ['Columns', f"{basic_info['columns']:,}"],
                ['Memory', basic_info['memory_usage']]
            ]
            
            table = axes[1, 1].table(cellText=table_data, loc='center', cellLoc='left')
            table.auto_set_font_size(False)
            table.set_fontsize(10)
            table.scale(1, 2)
            axes[1, 1].axis('off')
            axes[1, 1].set_title('Dataset Information')
            
            plt.tight_layout()
            plt.savefig(plot_path, dpi=150, bbox_inches='tight')
            plt.close()
            
            return plot_path
            
        except Exception as e:
            print(f"Visual report generation failed: {e}")
            return None