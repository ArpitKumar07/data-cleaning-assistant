"""
Unit tests for FileHandler class
"""
import unittest
import pandas as pd
import numpy as np
from pathlib import Path
import tempfile
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.file_handler import FileHandler

class TestFileHandler(unittest.TestCase):
    def setUp(self):
        """Set up test data"""
        self.handler = FileHandler()
        
        # Create test DataFrame
        self.test_df = pd.DataFrame({
            'ID': [1, 2, 3, 4, 5],
            'Name': ['Alice', 'Bob', 'Charlie', 'David', 'Eve'],
            'Age': [25, 30, 35, 40, 45],
            'Salary': [50000, 60000, 70000, 80000, 90000]
        })
    
    def test_detect_file_type(self):
        """Test file type detection"""
        # Test CSV
        self.assertEqual(self.handler.detect_file_type('data.csv'), '.csv')
        self.assertEqual(self.handler.detect_file_type('data.CSV'), '.csv')
        
        # Test Excel
        self.assertEqual(self.handler.detect_file_type('data.xlsx'), '.xlsx')
        self.assertEqual(self.handler.detect_file_type('data.XLS'), '.xls')
        
        # Test JSON
        self.assertEqual(self.handler.detect_file_type('data.json'), '.json')
    
    def test_read_write_csv(self):
        """Test CSV read/write operations"""
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Write test DataFrame to CSV
            success = self.handler.save_file(self.test_df, tmp_path)
            self.assertTrue(success)
            
            # Read it back
            df_read = self.handler.read_file(tmp_path)
            
            # Verify data integrity
            self.assertEqual(len(df_read), len(self.test_df))
            self.assertEqual(len(df_read.columns), len(self.test_df.columns))
            self.assertTrue(df_read.equals(self.test_df))
        
        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_read_write_excel(self):
        """Test Excel read/write operations"""
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Write test DataFrame to Excel
            success = self.handler.save_file(self.test_df, tmp_path)
            self.assertTrue(success)
            
            # Read it back
            df_read = self.handler.read_file(tmp_path)
            
            # Verify data integrity
            self.assertEqual(len(df_read), len(self.test_df))
            self.assertEqual(len(df_read.columns), len(self.test_df.columns))
            
            # Compare values (Excel might change dtypes slightly)
            for col in self.test_df.columns:
                if pd.api.types.is_numeric_dtype(self.test_df[col]):
                    self.assertTrue((df_read[col] == self.test_df[col]).all())
        
        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_file_metadata(self):
        """Test file metadata extraction"""
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Create a file
            self.test_df.to_csv(tmp_path, index=False)
            
            # Get metadata
            metadata = self.handler.get_file_metadata(tmp_path)
            
            # Verify metadata structure
            self.assertIn('filename', metadata)
            self.assertIn('extension', metadata)
            self.assertIn('size_bytes', metadata)
            self.assertIn('size_human', metadata)
            self.assertIn('created', metadata)
            self.assertIn('modified', metadata)
            self.assertIn('path', metadata)
            
            # Verify specific values
            self.assertEqual(metadata['extension'], '.csv')
            self.assertGreater(metadata['size_bytes'], 0)
        
        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_validate_dataframe(self):
        """Test DataFrame validation"""
        # Test valid DataFrame
        validation = self.handler.validate_dataframe(self.test_df)
        self.assertTrue(validation['is_valid'])
        self.assertEqual(validation['rows'], 5)
        self.assertEqual(validation['columns'], 4)
        
        # Test empty DataFrame
        empty_df = pd.DataFrame()
        validation = self.handler.validate_dataframe(empty_df)
        self.assertFalse(validation['is_valid'])
        self.assertIn('DataFrame is empty', validation['issues'])
        
        # Test DataFrame with empty column names
        bad_df = pd.DataFrame({'': [1, 2, 3], 'A': [4, 5, 6]})
        validation = self.handler.validate_dataframe(bad_df)
        self.assertFalse(validation['is_valid'])
        self.assertIn('Empty column names', validation['issues'])
    
    def test_unsupported_format(self):
        """Test handling of unsupported file formats"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            # Write some text
            with open(tmp_path, 'w') as f:
                f.write("This is a text file, not CSV")
            
            # Try to read unsupported format
            with self.assertRaises(ValueError):
                self.handler.read_file(tmp_path)
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_csv_with_different_delimiters(self):
        """Test CSV with different delimiters"""
        # Test semicolon-delimited CSV
        semicolon_data = "A;B;C\n1;2;3\n4;5;6"
        
        with tempfile.NamedTemporaryFile(suffix='.csv', mode='w', delete=False) as tmp:
            tmp.write(semicolon_data)
            tmp_path = tmp.name
        
        try:
            df = self.handler.read_file(tmp_path)
            self.assertEqual(len(df), 2)
            self.assertEqual(len(df.columns), 3)
            self.assertEqual(df.columns.tolist(), ['A', 'B', 'C'])
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    def test_save_unsupported_format(self):
        """Test saving with unsupported format"""
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as tmp:
            tmp_path = tmp.name
        
        try:
            with self.assertRaises(ValueError):
                self.handler.save_file(self.test_df, tmp_path)
        
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)

if __name__ == '__main__':
    unittest.main()