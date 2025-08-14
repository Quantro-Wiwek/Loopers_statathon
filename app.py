# app.py
# Main Streamlit UI for AI-enhanced data preparation, estimation, and report generation

import streamlit as st
import pandas as pd
import os
from processing import process_data
from report import generate_report
from database import save_settings, load_settings

def main():
    st.set_page_config(
        page_title="AI Data Preparation & Report Generator",
        page_icon="📊",
        layout="wide"
    )
    
    # Title and description
    st.title('📊 AI Data Preparation & Report Generator')
    st.markdown("Upload your CSV/Excel file and get a comprehensive data analysis report with cleaning, statistics, and visualizations!")
    
    # Sidebar for settings
    st.sidebar.header("⚙️ Processing Settings")
    
    # Data cleaning options
    st.sidebar.subheader("Data Cleaning")
    impute_missing = st.sidebar.checkbox("Handle Missing Values", value=True)
    imputation_method = st.sidebar.selectbox(
        "Imputation Method",
        ["mean", "median", "mode"],
        index=0
    )
    
    remove_outliers = st.sidebar.checkbox("Remove Outliers", value=True)
    outlier_method = st.sidebar.selectbox(
        "Outlier Detection Method",
        ["zscore", "iqr"],
        index=0
    )
    
    # File upload section
    st.header("📁 Upload Your Dataset")
    uploaded_file = st.file_uploader(
        "Choose a CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        help="Upload your dataset to analyze. Supported formats: CSV, Excel"
    )
    
    if uploaded_file is not None:
        try:
            # Load the data
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)
            
            st.success(f"✅ File uploaded successfully! Shape: {df.shape}")
            
            # Display data preview
            st.header("👀 Data Preview")
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("First 10 rows")
                st.dataframe(df.head(10))
            
            with col2:
                st.subheader("Dataset Info")
                st.write(f"**Rows:** {df.shape[0]:,}")
                st.write(f"**Columns:** {df.shape[1]}")
                st.write(f"**Data Types:**")
                for dtype in df.dtypes.value_counts().items():
                    st.write(f"- {dtype[0]}: {dtype[1]} columns")
            
            # Missing values summary
            st.subheader("Missing Values")
            missing_values = df.isnull().sum()
            if missing_values.sum() > 0:
                st.warning(f"Found {missing_values.sum()} missing values")
                missing_df = pd.DataFrame({
                    'Column': missing_values.index,
                    'Missing Count': missing_values.values,
                    'Percentage': (missing_values.values / len(df) * 100).round(2)
                })
                st.dataframe(missing_df[missing_df['Missing Count'] > 0])
            else:
                st.success("No missing values found!")
            
            # Process data button
            st.header("⚡ Process Data")
            
            settings = {
                'impute_missing': impute_missing,
                'imputation_method': imputation_method,
                'remove_outliers': remove_outliers,
                'outlier_method': outlier_method
            }
            
            if st.button("🔄 Process Data & Generate Report", type="primary"):
                with st.spinner("Processing data and generating report..."):
                    # Process the data
                    processed_df, processing_logs = process_data(df, settings)
                    
                    # Save processed data temporarily
                    temp_filename = f"processed_{uploaded_file.name}"
                    processed_df.to_csv(temp_filename, index=False)
                    
                    # Generate report
                    dataset_name = uploaded_file.name.split('.')[0].replace('_', ' ').title()
                    pdf_path = generate_report(processed_df, processing_logs, dataset_name)
                    
                    st.success("✅ Processing completed!")
                    
                    # Display processing results
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.subheader("📊 Processing Summary")
                        st.write(f"**Original shape:** {df.shape}")
                        st.write(f"**Processed shape:** {processed_df.shape}")
                        st.write(f"**Rows removed:** {df.shape[0] - processed_df.shape[0]}")
                    
                    with col2:
                        st.subheader("📝 Processing Logs")
                        for i, log in enumerate(processing_logs, 1):
                            st.write(f"{i}. {log}")
                    
                    # Download buttons
                    st.header("📥 Download Results")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Download PDF report
                        if os.path.exists(pdf_path):
                            with open(pdf_path, "rb") as pdf_file:
                                st.download_button(
                                    label="📄 Download PDF Report",
                                    data=pdf_file.read(),
                                    file_name=f"analysis_report_{uploaded_file.name.split('.')[0]}.pdf",
                                    mime="application/pdf"
                                )
                    
                    with col2:
                        # Download cleaned data
                        if os.path.exists(temp_filename):
                            with open(temp_filename, "rb") as csv_file:
                                st.download_button(
                                    label="📊 Download Cleaned Data",
                                    data=csv_file.read(),
                                    file_name=f"cleaned_{uploaded_file.name}",
                                    mime="text/csv"
                                )
            
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.info("Please make sure your file is a valid CSV or Excel file.")
    
    else:
        st.info("👆 Please upload a CSV or Excel file to get started.")
        
        # Show sample data format
        st.header("📋 Sample Data Format")
        st.write("Your data should be structured like this:")
        sample_data = pd.DataFrame({
            'Name': ['John', 'Jane', 'Bob'],
            'Age': [25, 30, 35],
            'Height': [175, 165, 180],
            'Weight': [70, 60, 85]
        })
        st.dataframe(sample_data)

if __name__ == "__main__":
    main()
