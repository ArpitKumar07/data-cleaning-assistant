import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# Generate 100,000 rows of test data
np.random.seed(42)
n_rows = 100000

data = {
    'Customer_ID': np.arange(1, n_rows + 1),
    'Name': [f'Customer_{i}' for i in range(1, n_rows + 1)],
    'Age': np.random.randint(18, 70, n_rows),
    'City': np.random.choice(['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'], n_rows),
    'Salary': np.random.normal(50000, 15000, n_rows).astype(int),
    'Join_Date': [(datetime.now() - timedelta(days=np.random.randint(0, 365*5))).strftime('%Y-%m-%d') for _ in range(n_rows)],
    'Email': [f'user{i}@example.com' for i in range(1, n_rows + 1)],
    'Phone': [f'+1-555-{np.random.randint(100, 999)}-{np.random.randint(1000, 9999)}' for _ in range(n_rows)],
    'Status': np.random.choice(['Active', 'Inactive', 'Pending'], n_rows, p=[0.7, 0.2, 0.1]),
    'Credit_Score': np.random.randint(300, 850, n_rows),
    'Purchase_Count': np.random.poisson(5, n_rows),
    'Last_Purchase': [(datetime.now() - timedelta(days=np.random.randint(0, 180))).strftime('%Y-%m-%d') if np.random.random() > 0.3 else None for _ in range(n_rows)],
    'Region': np.random.choice(['North', 'South', 'East', 'West'], n_rows),
    'Category': np.random.choice(['A', 'B', 'C', 'D'], n_rows),
    'Score': np.random.uniform(0, 100, n_rows)
}

# Introduce missing values (5% missing)
for col in ['Age', 'Salary', 'Credit_Score']:
    mask = np.random.random(n_rows) < 0.05
    data[col] = [np.nan if mask[i] else data[col][i] for i in range(n_rows)]

df = pd.DataFrame(data)

# Save to CSV
df.to_csv('sample_data/large_test_data.csv', index=False)
print(f"✓ Created test data with {n_rows:,} rows and {len(df.columns)} columns")
print(f"✓ File saved to: sample_data/large_test_data.csv")
print(f"✓ Missing values: {df.isnull().sum().sum():,}")
print(f"✓ Memory usage: {df.memory_usage().sum() / 1024 / 1024:.2f} MB")