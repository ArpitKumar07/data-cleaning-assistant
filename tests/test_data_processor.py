"""
Unit tests for DataProcessor class
"""
import unittest
import pandas as pd
import numpy as np
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.data_processor import DataProcessor

class TestDataProcessor(unittest.TestCase):
    def setUp(self):
        """Set up test data"""
        self.processor = DataProcessor()
        
        # Create test DataFrame
        self.test_data = pd.DataFrame({
            'A': [1, 2, np.nan, 4, 5],
            'B': ['a', 'b', 'c', 'a', 'b'],
            'C': [10.5, 20.3, 30.1, 40.7, 50.9],
            'D': ['2023-01-01', '2023-01-02', np.nan, '2023-01-04', '2023-01-05']
        })
    
    def test_load_dataframe(self):
        """Test loading DataFrame"""
        summary = self.processor.load_dataframe(self.test_data)
        
        self.assertIsNotNone(summary)
        self.assertEqual(summary['basic_info']['rows'], 5)
        self.assertEqual(summary['basic_info']['columns'], 4)
    
    def test_missing_values_analysis(self):
        """Test missing values analysis"""
        self.processor.load_dataframe(self.test_data)
        summary = self.processor.get_data_summary()
        
        self.assertEqual(summary['missing_values']['total_missing'], 2)  # 2 NaN values
        self.assertIn('A', summary['missing_values']['columns_with_missing'])
        self.assertIn('D', summary['missing_values']['columns_with_missing'])
    
    def test_handle_missing_values_mean(self):
        """Test missing value handling with mean"""
        self.processor.load_dataframe(self.test_data)
        
        # Fix missing values using mean
        summary = self.processor.handle_missing_values(strategy='mean', columns=['A'])
        
        # Check if missing values are fixed
        self.assertEqual(summary['missing_values']['total_missing'], 1)  # Only D should have missing now
        self.assertNotIn('A', summary['missing_values']['columns_with_missing'])
    
    def test_remove_duplicates(self):
        """Test duplicate removal"""
        # Create DataFrame with duplicates
        duplicate_data = pd.DataFrame({
            'X': [1, 2, 1, 3, 2],
            'Y': ['a', 'b', 'a', 'c', 'b']
        })
        
        self.processor.load_dataframe(duplicate_data)
        initial_rows = len(duplicate_data)
        
        # Remove duplicates
        summary = self.processor.remove_duplicates()
        
        # Check if duplicates removed
        self.assertLess(summary['basic_info']['rows'], initial_rows)
    
    def test_column_statistics(self):
        """Test column statistics generation"""
        self.processor.load_dataframe(self.test_data)
        
        stats = self.processor.get_column_statistics('A')
        
        self.assertIsNotNone(stats)
        self.assertEqual(stats['column_name'], 'A')
        self.assertEqual(stats['total_values'], 5)
        self.assertEqual(stats['null_count'], 1)
    
    def test_data_quality_score(self):
        """Test data quality score calculation"""
        self.processor.load_dataframe(self.test_data)
        summary = self.processor.get_data_summary()
        
        quality = summary['quality_score']
        
        self.assertIn('score', quality)
        self.assertIn('grade', quality)
        self.assertIn('breakdown', quality)
        
        # Score should be between 0 and 100
        self.assertGreaterEqual(quality['score'], 0)
        self.assertLessEqual(quality['score'], 100)
    
    def test_reset_to_original(self):
        """Test reset functionality"""
        self.processor.load_dataframe(self.test_data)
        original_shape = self.processor.current_df.shape
        
        # Modify data
        self.processor.handle_missing_values(strategy='zero')
        modified_shape = self.processor.current_df.shape
        
        # Reset
        self.processor.reset_to_original()
        reset_shape = self.processor.current_df.shape
        
        self.assertEqual(reset_shape, original_shape)
    
    def test_export_cleaned_data(self):
        """Test data export functionality"""
        self.processor.load_dataframe(self.test_data)
        
        # Create a temporary file path
        import tempfile
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            success = self.processor.export_cleaned_data(tmp_path, 'csv')
            self.assertTrue(success)
            
            # Verify file was created
            import os
            self.assertTrue(os.path.exists(tmp_path))
            
            # Verify content
            exported_df = pd.read_csv(tmp_path)
            self.assertEqual(len(exported_df), 5)
            self.assertEqual(len(exported_df.columns), 4)
        
        finally:
            # Clean up
            import os
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_cleaning_history(self):
        """Test cleaning history tracking"""
        self.processor.load_dataframe(self.test_data)
        
        # Perform some operations
        self.processor.handle_missing_values(strategy='mean')
        self.processor.remove_duplicates()
        
        history = self.processor.get_cleaning_history()
        
        self.assertGreaterEqual(len(history), 3)  # Initial load + 2 operations
        self.assertEqual(history[0]['operation'], 'Initial Load')
        self.assertEqual(history[1]['operation'], 'Handle Missing Values')
        self.assertEqual(history[2]['operation'], 'Remove Duplicates')

if __name__ == '__main__':
    unittest.main()