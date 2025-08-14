# processing.py
# Data cleaning & processing functions (imputation, outlier detection, etc.)

import pandas as pd
import numpy as np
from sklearn.impute import SimpleImputer
from scipy import stats

# Function to impute missing values (mean, median, mode)
def impute_missing_values(df, method='mean'):
    """Impute missing values using specified method"""
    logs = []
    df_cleaned = df.copy()
    
    for column in df_cleaned.columns:
        if df_cleaned[column].isnull().sum() > 0:
            missing_count = df_cleaned[column].isnull().sum()
            
            if df_cleaned[column].dtype in ['float64', 'int64']:
                if method == 'mean':
                    fill_value = df_cleaned[column].mean()
                elif method == 'median':
                    fill_value = df_cleaned[column].median()
                else:
                    fill_value = df_cleaned[column].mode()[0] if not df_cleaned[column].mode().empty else 0
                    
                df_cleaned[column].fillna(fill_value, inplace=True)
                logs.append(f"Imputed {missing_count} missing values in '{column}' using {method}: {fill_value:.2f}")
            else:
                # For categorical data, use mode
                fill_value = df_cleaned[column].mode()[0] if not df_cleaned[column].mode().empty else 'Unknown'
                df_cleaned[column].fillna(fill_value, inplace=True)
                logs.append(f"Imputed {missing_count} missing values in '{column}' using mode: {fill_value}")
    
    return df_cleaned, logs

# Function to detect outliers (z-score, IQR)
def detect_outliers(df, method='zscore', threshold=3):
    """Detect outliers using z-score or IQR method"""
    outlier_indices = set()
    logs = []
    
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    
    for column in numeric_columns:
        if method == 'zscore':
            z_scores = np.abs(stats.zscore(df[column]))
            column_outliers = df[z_scores > threshold].index
        else:  # IQR method
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            column_outliers = df[(df[column] < lower_bound) | (df[column] > upper_bound)].index
        
        outlier_indices.update(column_outliers)
        logs.append(f"Detected {len(column_outliers)} outliers in '{column}' using {method}")
    
    return list(outlier_indices), logs

# Function to remove outliers
def remove_outliers(df, outlier_indices):
    """Remove outlier rows from dataframe"""
    df_cleaned = df.drop(outlier_indices)
    log = f"Removed {len(outlier_indices)} outlier rows from dataset"
    return df_cleaned, log

# Main data processing pipeline
def process_data(df, settings):
    """Main data processing pipeline"""
    all_logs = []
    processed_df = df.copy()
    
    # Step 1: Handle missing values
    if settings.get('impute_missing', True):
        processed_df, imputation_logs = impute_missing_values(processed_df, settings.get('imputation_method', 'mean'))
        all_logs.extend(imputation_logs)
    
    # Step 2: Detect and remove outliers
    if settings.get('remove_outliers', True):
        outlier_indices, outlier_detection_logs = detect_outliers(processed_df, settings.get('outlier_method', 'zscore'))
        all_logs.extend(outlier_detection_logs)
        
        if outlier_indices:
            processed_df, outlier_removal_log = remove_outliers(processed_df, outlier_indices)
            all_logs.append(outlier_removal_log)
    
    all_logs.append(f"Final dataset shape: {processed_df.shape}")
    return processed_df, all_logs
