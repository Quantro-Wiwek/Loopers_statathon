#!/usr/bin/env python3
"""
Test script to create sample data with monthly information and test enhanced PDF report generation
"""

import pandas as pd
import numpy as np
from report import generate_report
from processing import process_data

def create_monthly_sales_data():
    """Create sample monthly sales data for testing"""
    months = ['January', 'February', 'March', 'April', 'May', 'June',
              'July', 'August', 'September', 'October', 'November', 'December']
    
    # Create sample data
    np.random.seed(42)
    data = []
    
    for month in months:
        # Generate 20-30 records per month
        num_records = np.random.randint(20, 31)
        for _ in range(num_records):
            data.append({
                'Month': month,
                'Sales_Amount': np.random.normal(5000, 1500),  # Average $5000 with variation
                'Units_Sold': np.random.randint(10, 100),
                'Customer_Rating': np.random.uniform(3.0, 5.0),
                'Region': np.random.choice(['North', 'South', 'East', 'West'], p=[0.3, 0.25, 0.25, 0.2]),
                'Product_Category': np.random.choice(['Electronics', 'Clothing', 'Home', 'Books'], p=[0.4, 0.3, 0.2, 0.1]),
                'Discount_Applied': np.random.choice([True, False], p=[0.3, 0.7])
            })
    
    df = pd.DataFrame(data)
    
    # Add some missing values and outliers for testing
    df.loc[np.random.choice(df.index, 15), 'Customer_Rating'] = np.nan
    df.loc[np.random.choice(df.index, 5), 'Sales_Amount'] = np.random.uniform(15000, 20000)  # Outliers
    
    return df

def test_enhanced_report():
    """Test the enhanced report generation with monthly data"""
    print("Creating sample monthly sales data...")
    df = create_monthly_sales_data()
    
    # Save sample data
    df.to_csv('monthly_sales_sample.csv', index=False)
    print(f"Sample data created: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    print(f"Sample data:\n{df.head()}")
    
    # Process the data
    print("\nProcessing data...")
    settings = {
        'impute_missing': True,
        'imputation_method': 'mean',
        'remove_outliers': True,
        'outlier_method': 'zscore'
    }
    
    processed_df, logs = process_data(df, settings)
    print(f"Processed data shape: {processed_df.shape}")
    print("Processing logs:")
    for log in logs:
        print(f"  - {log}")
    
    # Generate enhanced report
    print("\nGenerating enhanced PDF report...")
    pdf_path = generate_report(processed_df, logs, "Monthly Sales Analysis")
    print(f"Enhanced PDF report generated: {pdf_path}")
    
    return pdf_path

if __name__ == "__main__":
    test_enhanced_report()
