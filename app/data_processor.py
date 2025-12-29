"""
Advanced data processing and cleaning operations
"""
import pandas as pd
import numpy as np
from scipy import stats
import re
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import warnings
warnings.filterwarnings('ignore')

class DataProcessor:
    def __init__(self):
        self.original_df = None
        self.current_df = None
        self.cleaning_history = []
        self.column_stats_cache = {}
    
    def load_dataframe(self, df):
        """Load a DataFrame for processing"""
        self.original_df = df.copy()
        self.current_df = df.copy()
        self.column_stats_cache = {}
        self.cleaning_history = [{
            'timestamp': datetime.now(),
            'operation': 'Initial Load',
            'details': f'Loaded {len(df)} rows × {len(df.columns)} columns'
        }]
        return self.get_data_summary()
    
    def get_data_summary(self):
        """Get comprehensive summary of current DataFrame"""
        if self.current_df is None:
            return None
        
        df = self.current_df
        
        summary = {
            'basic_info': {
                'rows': len(df),
                'columns': len(df.columns),
                'total_cells': len(df) * len(df.columns),
                'memory_usage': self._calculate_memory_usage(df),
                'shape': f"{len(df)} × {len(df.columns)}"
            },
            'data_types': self._get_data_types(df),
            'missing_values': self._analyze_missing_values(df),
            'unique_values': self._analyze_unique_values(df),
            'statistical_summary': self._get_statistical_summary(df),
            'quality_score': self._calculate_quality_score(df)
        }
        
        return summary
    
    def _calculate_memory_usage(self, df):
        """Calculate memory usage in human-readable format"""
        memory_bytes = df.memory_usage(deep=True).sum()
        for unit in ['B', 'KB', 'MB', 'GB']:
            if memory_bytes < 1024.0:
                return f"{memory_bytes:.2f} {unit}"
            memory_bytes /= 1024.0
        return f"{memory_bytes:.2f} TB"
    
    def _get_data_types(self, df):
        """Get data type distribution"""
        dtype_counts = df.dtypes.value_counts().to_dict()
        dtype_info = {}
        
        for dtype, count in dtype_counts.items():
            dtype_info[str(dtype)] = {
                'count': int(count),
                'percentage': f"{(count / len(df.columns)) * 100:.1f}%",
                'columns': list(df.select_dtypes(include=[dtype]).columns)
            }
        
        return dtype_info
    
    def _analyze_missing_values(self, df):
        """Analyze missing values in the DataFrame"""
        missing_counts = df.isnull().sum()
        missing_percentage = (missing_counts / len(df)) * 100
        
        missing_info = {
            'total_missing': int(missing_counts.sum()),
            'total_missing_percentage': f"{(missing_counts.sum() / (len(df) * len(df.columns))) * 100:.2f}%",
            'columns_with_missing': {},
            'missing_heatmap': df.isnull().sum().to_dict()
        }
        
        # Get columns with missing values
        for col in df.columns[missing_counts > 0]:
            missing_info['columns_with_missing'][col] = {
                'count': int(missing_counts[col]),
                'percentage': f"{missing_percentage[col]:.2f}%",
                'dtype': str(df[col].dtype)
            }
        
        return missing_info
    
    def _analyze_unique_values(self, df):
        """Analyze unique values in each column"""
        unique_info = {}
        
        for col in df.columns:
            unique_count = df[col].nunique()
            unique_percentage = (unique_count / len(df)) * 100
            
            unique_info[col] = {
                'unique_count': int(unique_count),
                'unique_percentage': f"{unique_percentage:.2f}%",
                'sample_values': list(df[col].dropna().unique()[:5]),
                'is_categorical': unique_count <= 20 or unique_percentage < 5
            }
        
        return unique_info
    
    def _get_statistical_summary(self, df):
        """Get statistical summary for numeric columns"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            return {"message": "No numeric columns found"}
        
        stats_info = {}
        for col in numeric_cols:
            col_data = df[col].dropna()
            
            if len(col_data) > 0:
                stats_info[col] = {
                    'mean': float(col_data.mean()),
                    'median': float(col_data.median()),
                    'std': float(col_data.std()),
                    'min': float(col_data.min()),
                    'max': float(col_data.max()),
                    'q1': float(col_data.quantile(0.25)),
                    'q3': float(col_data.quantile(0.75)),
                    'iqr': float(col_data.quantile(0.75) - col_data.quantile(0.25)),
                    'skewness': float(col_data.skew()),
                    'outliers': self._detect_outliers_iqr(col_data)
                }
        
        return stats_info
    
    def _detect_outliers_iqr(self, series):
        """Detect outliers using IQR method"""
        Q1 = series.quantile(0.25)
        Q3 = series.quantile(0.75)
        IQR = Q3 - Q1
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR
        
        outliers = series[(series < lower_bound) | (series > upper_bound)]
        return {
            'count': int(len(outliers)),
            'percentage': f"{(len(outliers) / len(series)) * 100:.2f}%",
            'bounds': {'lower': float(lower_bound), 'upper': float(upper_bound)}
        }
    
    def _calculate_quality_score(self, df):
        """Calculate data quality score (0-100)"""
        if len(df) == 0:
            return 0
        
        scores = []
        
        # 1. Completeness score (30%)
        missing_percentage = df.isnull().sum().sum() / (len(df) * len(df.columns))
        completeness_score = (1 - missing_percentage) * 30
        scores.append(completeness_score)
        
        # 2. Uniqueness score (20%)
        duplicate_percentage = df.duplicated().sum() / len(df)
        uniqueness_score = (1 - duplicate_percentage) * 20
        scores.append(uniqueness_score)
        
        # 3. Consistency score (25%)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        consistency_score = 0
        
        if len(numeric_cols) > 0:
            # Check for infinite values
            inf_count = np.isinf(df[numeric_cols]).sum().sum()
            inf_percentage = inf_count / (len(df) * len(numeric_cols))
            consistency_score = (1 - inf_percentage) * 25
        else:
            consistency_score = 25  # Full score if no numeric columns
        
        scores.append(consistency_score)
        
        # 4. Validity score (25%)
        # Check for column names validity
        valid_col_names = all([isinstance(col, str) and col.strip() != '' for col in df.columns])
        validity_score = 25 if valid_col_names else 15
        scores.append(validity_score)
        
        total_score = sum(scores)
        return {
            'score': min(100, total_score),
            'breakdown': {
                'completeness': completeness_score,
                'uniqueness': uniqueness_score,
                'consistency': consistency_score,
                'validity': validity_score
            },
            'grade': self._get_quality_grade(total_score)
        }
    
    def _get_quality_grade(self, score):
        """Convert score to letter grade"""
        if score >= 90: return 'A+'
        elif score >= 80: return 'A'
        elif score >= 70: return 'B'
        elif score >= 60: return 'C'
        elif score >= 50: return 'D'
        else: return 'F'
    
    # Data Cleaning Operations
    def handle_missing_values(self, strategy='mean', custom_value=None, columns=None):
        """Handle missing values with various strategies"""
        if self.current_df is None:
            return None
        
        df = self.current_df.copy()
        
        if columns is None:
            columns = df.columns
        
        operation_details = {
            'strategy': strategy,
            'columns': list(columns),
            'affected_rows': 0
        }
        
        for col in columns:
            if col in df.columns and df[col].isnull().any():
                missing_count = df[col].isnull().sum()
                
                if strategy == 'mean' and pd.api.types.is_numeric_dtype(df[col]):
                    df[col].fillna(df[col].mean(), inplace=True)
                elif strategy == 'median' and pd.api.types.is_numeric_dtype(df[col]):
                    df[col].fillna(df[col].median(), inplace=True)
                elif strategy == 'mode':
                    df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 0, inplace=True)
                elif strategy == 'forward_fill':
                    df[col].fillna(method='ffill', inplace=True)
                elif strategy == 'backward_fill':
                    df[col].fillna(method='bfill', inplace=True)
                elif strategy == 'zero':
                    df[col].fillna(0, inplace=True)
                elif strategy == 'custom' and custom_value is not None:
                    df[col].fillna(custom_value, inplace=True)
                elif strategy == 'drop':
                    df.dropna(subset=[col], inplace=True)
                
                operation_details['affected_rows'] += missing_count
        
        self.current_df = df
        self._add_to_history('Handle Missing Values', operation_details)
        
        return self.get_data_summary()
    
    def remove_duplicates(self, subset=None, keep='first'):
        """Remove duplicate rows"""
        if self.current_df is None:
            return None
        
        initial_rows = len(self.current_df)
        self.current_df.drop_duplicates(subset=subset, keep=keep, inplace=True)
        removed_count = initial_rows - len(self.current_df)
        
        operation_details = {
            'subset': subset,
            'keep': keep,
            'removed_rows': removed_count
        }
        
        self._add_to_history('Remove Duplicates', operation_details)
        return self.get_data_summary()
    
    def change_data_types(self, column_type_map):
        """Change data types of specified columns"""
        if self.current_df is None:
            return None
        
        df = self.current_df.copy()
        operation_details = {'changes': []}
        
        for col, new_type in column_type_map.items():
            if col in df.columns:
                old_type = str(df[col].dtype)
                try:
                    if new_type == 'numeric':
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    elif new_type == 'datetime':
                        df[col] = pd.to_datetime(df[col], errors='coerce')
                    elif new_type == 'category':
                        df[col] = df[col].astype('category')
                    elif new_type == 'string':
                        df[col] = df[col].astype(str)
                    
                    operation_details['changes'].append({
                        'column': col,
                        'old_type': old_type,
                        'new_type': new_type,
                        'success': True
                    })
                except Exception as e:
                    operation_details['changes'].append({
                        'column': col,
                        'old_type': old_type,
                        'new_type': new_type,
                        'success': False,
                        'error': str(e)
                    })
        
        self.current_df = df
        self._add_to_history('Change Data Types', operation_details)
        return self.get_data_summary()
    
    def remove_outliers(self, method='iqr', columns=None, threshold=1.5):
        """Remove outliers from numeric columns"""
        if self.current_df is None:
            return None
        
        df = self.current_df.copy()
        
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns
        
        initial_rows = len(df)
        operation_details = {
            'method': method,
            'threshold': threshold,
            'columns': list(columns),
            'removed_rows': 0
        }
        
        for col in columns:
            if col in df.columns and pd.api.types.is_numeric_dtype(df[col]):
                col_data = df[col].dropna()
                
                if method == 'iqr':
                    Q1 = col_data.quantile(0.25)
                    Q3 = col_data.quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - threshold * IQR
                    upper_bound = Q3 + threshold * IQR
                    
                    # Keep only non-outliers
                    mask = (df[col] >= lower_bound) & (df[col] <= upper_bound)
                    df = df[mask | df[col].isna()]
                
                elif method == 'zscore':
                    z_scores = np.abs(stats.zscore(col_data))
                    mask = z_scores < threshold
                    # Keep rows where z-score is below threshold
                    df = df[mask.reindex(df.index, fill_value=True)]
        
        removed_count = initial_rows - len(df)
        operation_details['removed_rows'] = removed_count
        
        self.current_df = df.reset_index(drop=True)
        self._add_to_history('Remove Outliers', operation_details)
        return self.get_data_summary()
    
    def standardize_text(self, columns=None, case='lower', remove_extra_spaces=True):
        """Standardize text columns"""
        if self.current_df is None:
            return None
        
        df = self.current_df.copy()
        
        if columns is None:
            # Automatically detect text columns
            columns = df.select_dtypes(include=['object', 'string']).columns
        
        operation_details = {
            'columns': list(columns),
            'case': case,
            'remove_extra_spaces': remove_extra_spaces
        }
        
        for col in columns:
            if col in df.columns:
                # Convert to string first
                df[col] = df[col].astype(str)
                
                # Apply transformations
                if case == 'lower':
                    df[col] = df[col].str.lower()
                elif case == 'upper':
                    df[col] = df[col].str.upper()
                elif case == 'title':
                    df[col] = df[col].str.title()
                
                if remove_extra_spaces:
                    df[col] = df[col].str.strip()
                    df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
        
        self.current_df = df
        self._add_to_history('Standardize Text', operation_details)
        return self.get_data_summary()
    
    def get_column_statistics(self, column_name):
        """Get detailed statistics for a specific column"""
        if self.current_df is None or column_name not in self.current_df.columns:
            return None
        
        col_data = self.current_df[column_name]
        
        stats = {
            'column_name': column_name,
            'data_type': str(col_data.dtype),
            'total_values': len(col_data),
            'non_null': col_data.count(),
            'null_count': col_data.isnull().sum(),
            'null_percentage': f"{(col_data.isnull().sum() / len(col_data)) * 100:.2f}%",
            'unique_values': col_data.nunique(),
            'unique_percentage': f"{(col_data.nunique() / len(col_data)) * 100:.2f}%",
            'most_frequent': {
                'value': str(col_data.mode()[0]) if not col_data.mode().empty else 'N/A',
                'count': int(col_data.value_counts().iloc[0]) if not col_data.value_counts().empty else 0,
                'frequency': f"{(col_data.value_counts().iloc[0] / len(col_data)) * 100:.2f}%" if not col_data.value_counts().empty else '0%'
            } if len(col_data) > 0 else {},
            'sample_data': col_data.head(10).tolist()
        }
        
        # Add numeric-specific statistics
        if pd.api.types.is_numeric_dtype(col_data):
            numeric_data = col_data.dropna()
            if len(numeric_data) > 0:
                stats.update({
                    'numeric_stats': {
                        'mean': float(numeric_data.mean()),
                        'median': float(numeric_data.median()),
                        'std': float(numeric_data.std()),
                        'min': float(numeric_data.min()),
                        'max': float(numeric_data.max()),
                        'q1': float(numeric_data.quantile(0.25)),
                        'q3': float(numeric_data.quantile(0.75)),
                        'range': float(numeric_data.max() - numeric_data.min()),
                        'skew': float(numeric_data.skew()),
                        'kurtosis': float(numeric_data.kurtosis())
                    }
                })
        
        # Add datetime-specific statistics
        elif pd.api.types.is_datetime64_any_dtype(col_data):
            datetime_data = col_data.dropna()
            if len(datetime_data) > 0:
                stats.update({
                    'datetime_stats': {
                        'min_date': datetime_data.min().strftime('%Y-%m-%d'),
                        'max_date': datetime_data.max().strftime('%Y-%m-%d'),
                        'date_range_days': (datetime_data.max() - datetime_data.min()).days,
                        'unique_dates': datetime_data.dt.date.nunique()
                    }
                })
        
        self.column_stats_cache[column_name] = stats
        return stats
    
    def export_cleaned_data(self, filepath, format='csv'):
        """Export the cleaned data to a file"""
        if self.current_df is None:
            return False
        
        try:
            if format == 'csv':
                self.current_df.to_csv(filepath, index=False)
            elif format == 'excel':
                self.current_df.to_excel(filepath, index=False)
            elif format == 'json':
                self.current_df.to_json(filepath, orient='records', indent=2)
            else:
                return False
            
            return True
        except Exception as e:
            print(f"Export error: {e}")
            return False
    
    def get_cleaning_history(self):
        """Get the history of cleaning operations"""
        return self.cleaning_history
    
    def _add_to_history(self, operation, details):
        """Add an operation to the cleaning history"""
        self.cleaning_history.append({
            'timestamp': datetime.now(),
            'operation': operation,
            'details': details
        })
    
    def reset_to_original(self):
        """Reset the data to its original state"""
        if self.original_df is not None:
            self.current_df = self.original_df.copy()
            self._add_to_history('Reset to Original', {})
            return self.get_data_summary()
        return None
    
    def get_current_dataframe(self):
        """Get the current DataFrame"""
        return self.current_df