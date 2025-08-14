# test_bmi_report.py
# Test script to generate BMI data report with cleaning and charts

import pandas as pd
from processing import process_data
from report import generate_report

def test_bmi_report():
    # Load BMI dataset
    df = pd.read_csv('datasets_420115_802391_bmi_data.csv')
    print(f"Original dataset shape: {df.shape}")
    print(f"Missing values per column:\n{df.isnull().sum()}")
    
    # Define processing settings
    settings = {
        'impute_missing': True,
        'imputation_method': 'mean',
        'remove_outliers': True,
        'outlier_method': 'zscore'
    }
    
    # Process the data
    processed_df, processing_logs = process_data(df, settings)
    print(f"\nProcessed dataset shape: {processed_df.shape}")
    
    # Print processing logs
    print("\nData Processing Logs:")
    for log in processing_logs:
        print(f"- {log}")
    
    # Generate comprehensive report
    pdf_path = generate_report(processed_df, processing_logs)
    print(f"\nPDF report generated: {pdf_path}")
    
    return pdf_path

if __name__ == '__main__':
    test_bmi_report()
