# app.py
# Main Streamlit UI for AI-enhanced data preparation, estimation, and report generation

import streamlit as st
import pandas as pd
import numpy as np
import os
import io
from processing import process_data
from report import generate_report
from database import save_settings, load_settings
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

def load_data(uploaded_file):
    """Load data from uploaded file with enhanced error handling"""
    try:
        if uploaded_file.name.endswith('.csv'):
            # Try different encodings for CSV
            try:
                df = pd.read_csv(uploaded_file, encoding='utf-8')
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding='latin-1')
        else:
            df = pd.read_excel(uploaded_file)
        return df, None
    except Exception as e:
        return None, str(e)

def display_data_quality(df):
    """Display comprehensive data quality metrics"""
    st.subheader("🔍 Data Quality Assessment")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Rows", f"{len(df):,}")
    
    with col2:
        st.metric("Total Columns", len(df.columns))
    
    with col3:
        missing_pct = (df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        st.metric("Missing Data %", f"{missing_pct:.1f}%")
    
    with col4:
        duplicates = df.duplicated().sum()
        st.metric("Duplicate Rows", duplicates)
    
    # Data types breakdown with error handling
    try:
        st.subheader("📊 Data Types Distribution")
        dtype_counts = df.dtypes.value_counts()
        
        # Convert to proper format for Plotly
        dtype_data = pd.DataFrame({
            'Data Type': dtype_counts.index.astype(str),
            'Count': dtype_counts.values
        })
        
        fig = px.pie(dtype_data, values='Count', names='Data Type', 
                     title="Column Types Distribution")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.warning(f"Could not generate data types chart: {str(e)}")
        # Fallback to simple display
        st.write("**Data Types:**")
        st.write(dtype_counts)

def display_missing_values_analysis(df):
    """Enhanced missing values visualization"""
    missing_values = df.isnull().sum()
    if missing_values.sum() > 0:
        st.subheader("❌ Missing Values Analysis")
        
        # Missing values heatmap data
        missing_df = pd.DataFrame({
            'Column': missing_values.index,
            'Missing Count': missing_values.values,
            'Percentage': (missing_values.values / len(df) * 100).round(2),
            'Data Type': df.dtypes.values
        })
        missing_df = missing_df[missing_df['Missing Count'] > 0]
        
        if not missing_df.empty:
            try:
                # Bar chart of missing values
                fig = px.bar(missing_df, x='Column', y='Percentage', 
                            title="Missing Values by Column (%)",
                            color='Percentage', color_continuous_scale='Reds')
                fig.update_xaxis(tickangle=45)
                st.plotly_chart(fig, use_container_width=True)
            except Exception as e:
                st.warning(f"Could not generate missing values chart: {str(e)}")
            
            # Detailed table
            st.dataframe(missing_df, use_container_width=True)
        else:
            st.success("✅ No missing values found!")
    else:
        st.success("✅ No missing values found!")

def display_statistical_summary(df):
    """Display enhanced statistical summary"""
    st.subheader("📈 Statistical Summary")
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    categorical_cols = df.select_dtypes(include=['object']).columns
    
    if len(numeric_cols) > 0:
        st.write("**Numeric Columns:**")
        
        # Enhanced describe with additional statistics
        desc = df[numeric_cols].describe()
        
        # Add additional metrics
        additional_metrics = pd.DataFrame({
            col: {
                'variance': df[col].var(),
                'skewness': df[col].skew(),
                'kurtosis': df[col].kurtosis()
            } for col in numeric_cols
        }).T
        
        # Combine descriptions
        enhanced_desc = pd.concat([desc, additional_metrics.T])
        st.dataframe(enhanced_desc.round(4), use_container_width=True)
        
        # Distribution plots for numeric columns
        if len(numeric_cols) <= 4:  # Limit to 4 columns for performance
            st.write("**Distribution Plots:**")
            cols = st.columns(min(2, len(numeric_cols)))
            for i, col in enumerate(numeric_cols[:4]):
                with cols[i % 2]:
                    try:
                        fig = px.histogram(df, x=col, title=f'Distribution of {col}',
                                         marginal="box", nbins=30)
                        st.plotly_chart(fig, use_container_width=True)
                    except Exception as e:
                        st.warning(f"Could not generate chart for {col}: {str(e)}")
                        # Fallback to simple histogram
                        fig = px.histogram(df, x=col, title=f'Distribution of {col}', nbins=30)
                        st.plotly_chart(fig, use_container_width=True)
    
    if len(categorical_cols) > 0:
        st.write("**Categorical Columns:**")
        cat_summary = pd.DataFrame({
            'Column': categorical_cols,
            'Unique Values': [df[col].nunique() for col in categorical_cols],
            'Most Frequent': [df[col].mode().iloc[0] if not df[col].mode().empty else 'N/A' for col in categorical_cols],
            'Frequency': [df[col].value_counts().iloc[0] if not df[col].empty else 0 for col in categorical_cols]
        })
        st.dataframe(cat_summary, use_container_width=True)

def display_correlation_matrix(df):
    """Display correlation matrix for numeric columns"""
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    
    if len(numeric_cols) > 1:
        st.subheader("🔗 Correlation Analysis")
        
        # Calculate correlation matrix
        corr_matrix = df[numeric_cols].corr()
        
        try:
            # Interactive heatmap
            fig = px.imshow(corr_matrix.values, 
                           title="Correlation Matrix",
                           labels=dict(color="Correlation"),
                           x=corr_matrix.columns.tolist(),
                           y=corr_matrix.columns.tolist(),
                           color_continuous_scale='RdBu',
                           aspect="auto")
            fig.update_layout(width=600, height=500)
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"Could not generate correlation heatmap: {str(e)}")
            # Fallback to showing correlation matrix as table
            st.dataframe(corr_matrix.round(3), use_container_width=True)
        
        # Highlight strong correlations
        strong_corr = []
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_val = corr_matrix.iloc[i, j]
                if abs(corr_val) > 0.7:
                    strong_corr.append({
                        'Variable 1': corr_matrix.columns[i],
                        'Variable 2': corr_matrix.columns[j],
                        'Correlation': corr_val
                    })
        
        if strong_corr:
            st.write("**Strong Correlations (|r| > 0.7):**")
            st.dataframe(pd.DataFrame(strong_corr), use_container_width=True)



def main():
    st.set_page_config(
        page_title="AI Data Analysis Platform",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better styling
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #667eea;
    }
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1 style="color: white; margin: 0;">🚀 AI-Powered Data Analysis Platform</h1>
        <p style="color: white; margin: 0; opacity: 0.9;">
            Upload your dataset and get comprehensive analysis with automated cleaning, 
            statistical insights, and professional reports!
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for advanced settings
    with st.sidebar:
        st.header("⚙️ Analysis Configuration")
        
        # Data cleaning options
        with st.expander("🧹 Data Cleaning Options", expanded=True):
            impute_missing = st.checkbox("Handle Missing Values", value=True)
            imputation_method = st.selectbox(
                "Imputation Method",
                ["mean", "median", "mode", "forward_fill", "backward_fill"],
                index=0,
                help="Choose how to handle missing values"
            )
            
            remove_outliers = st.checkbox("Remove Outliers", value=True)
            outlier_method = st.selectbox(
                "Outlier Detection Method",
                ["zscore", "iqr", "isolation_forest"],
                index=0,
                help="Choose outlier detection algorithm"
            )
            
            outlier_threshold = st.slider(
                "Outlier Threshold",
                min_value=1.5,
                max_value=4.0,
                value=3.0,
                step=0.5,
                help="Threshold for outlier detection"
            )
        
        # Report customization
        with st.expander("📊 Report Settings"):
            include_charts = st.checkbox("Include Visualizations", value=True)
            chart_style = st.selectbox("Chart Style", ["modern", "classic", "minimal"])
            report_format = st.selectbox("Report Format", ["PDF", "HTML", "Both"])
            
        # Advanced options
        with st.expander("🔧 Advanced Options"):
            sample_size = st.number_input(
                "Sample Size (0 = use all data)",
                min_value=0,
                max_value=100000,
                value=0,
                help="Limit analysis to first N rows for large datasets"
            )
            
            random_seed = st.number_input("Random Seed", value=42)
    
    # Main content area
    tab1, tab2, tab3 = st.tabs(["📁 Data Upload", "🔍 Data Exploration", "📊 Analysis Results"])
    
    with tab1:
        st.header("📁 Upload Your Dataset")
        
        # File upload with enhanced options
        uploaded_file = st.file_uploader(
            "Choose your data file",
            type=['csv', 'xlsx', 'xls', 'json', 'parquet'],
            help="Supported formats: CSV, Excel, JSON, Parquet"
        )
        
        # Sample datasets
        st.subheader("📋 Or Try Sample Datasets")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 Sales Data Sample"):
                sample_data = pd.DataFrame({
                    'Date': pd.date_range('2023-01-01', periods=100),
                    'Sales': np.random.normal(1000, 200, 100),
                    'Region': np.random.choice(['North', 'South', 'East', 'West'], 100),
                    'Product': np.random.choice(['A', 'B', 'C'], 100)
                })
                st.session_state.sample_data = sample_data
                st.success("Sample sales data loaded!")
        
        with col2:
            if st.button("👥 Customer Data Sample"):
                sample_data = pd.DataFrame({
                    'Age': np.random.randint(18, 70, 100),
                    'Income': np.random.normal(50000, 15000, 100),
                    'Spending': np.random.normal(2000, 500, 100),
                    'Category': np.random.choice(['Premium', 'Standard', 'Basic'], 100)
                })
                st.session_state.sample_data = sample_data
                st.success("Sample customer data loaded!")
        
        with col3:
            if st.button("🏠 Real Estate Sample"):
                sample_data = pd.DataFrame({
                    'Price': np.random.normal(300000, 100000, 100),
                    'Size': np.random.normal(1500, 500, 100),
                    'Bedrooms': np.random.randint(1, 6, 100),
                    'Location': np.random.choice(['Urban', 'Suburban', 'Rural'], 100)
                })
                st.session_state.sample_data = sample_data
                st.success("Sample real estate data loaded!")
    
    # Determine which data to use
    df = None
    if uploaded_file is not None:
        df, error = load_data(uploaded_file)
        if error:
            st.error(f"❌ Error loading file: {error}")
            return
        else:
            dataset_name = uploaded_file.name.split('.')[0].replace('_', ' ').title()
    elif 'sample_data' in st.session_state:
        df = st.session_state.sample_data
        dataset_name = "Sample Dataset"
    
    if df is not None:
        # Apply sample size limit if specified
        if sample_size > 0 and len(df) > sample_size:
            df = df.head(sample_size)
            st.info(f"ℹ️ Analysis limited to first {sample_size:,} rows")
        
        with tab2:
            st.header("🔍 Data Exploration")
            
            # Data overview
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader("📋 Data Preview")
                st.dataframe(df.head(10), use_container_width=True)
            
            with col2:
                display_data_quality(df)
            
            # Missing values analysis
            display_missing_values_analysis(df)
            
            # Statistical summary
            display_statistical_summary(df)
            
            # Correlation analysis
            display_correlation_matrix(df)
        
        with tab3:
            st.header("⚡ Generate Analysis Report")
            
            # Settings summary
            settings = {
                'impute_missing': impute_missing,
                'imputation_method': imputation_method,
                'remove_outliers': remove_outliers,
                'outlier_method': outlier_method,
                'outlier_threshold': outlier_threshold,
                'include_charts': include_charts,
                'chart_style': chart_style,
                'random_seed': random_seed
            }
            
            # Display current settings
            st.subheader("🔧 Current Settings")
            settings_df = pd.DataFrame([
                ["Handle Missing Values", "✅" if impute_missing else "❌"],
                ["Imputation Method", imputation_method],
                ["Remove Outliers", "✅" if remove_outliers else "❌"],
                ["Outlier Method", outlier_method],
                ["Include Charts", "✅" if include_charts else "❌"],
                ["Chart Style", chart_style]
            ], columns=["Setting", "Value"])
            st.dataframe(settings_df, use_container_width=True, hide_index=True)
            
            # Process button
            if st.button("🚀 Generate Comprehensive Report", type="primary", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                try:
                    # Step 1: Data processing
                    status_text.text("📊 Processing data...")
                    progress_bar.progress(25)
                    
                    processed_df, processing_logs = process_data(df, settings)
                    
                    # Step 2: Generate report
                    status_text.text("📄 Generating report...")
                    progress_bar.progress(75)
                    
                    pdf_path = generate_report(processed_df, processing_logs, dataset_name)
                    
                    # Step 3: Complete
                    progress_bar.progress(100)
                    status_text.text("✅ Analysis complete!")
                    
                    # Results summary
                    st.success("🎉 Analysis completed successfully!")
                    
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric(
                            "Original Rows", 
                            f"{len(df):,}",
                            delta=None
                        )
                    
                    with col2:
                        st.metric(
                            "Processed Rows", 
                            f"{len(processed_df):,}",
                            delta=f"{len(processed_df) - len(df):,}"
                        )
                    
                    with col3:
                        data_quality = ((len(processed_df) - processed_df.isnull().sum().sum()) / 
                                      (len(processed_df) * len(processed_df.columns))) * 100
                        st.metric(
                            "Data Quality",
                            f"{data_quality:.1f}%"
                        )
                    
                    # Processing logs
                    st.subheader("📝 Processing Summary")
                    for i, log in enumerate(processing_logs, 1):
                        st.write(f"**{i}.** {log}")
                    
                    # Download section
                    st.subheader("📥 Download Results")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if os.path.exists(pdf_path):
                            with open(pdf_path, "rb") as pdf_file:
                                st.download_button(
                                    label="📄 Download PDF Report",
                                    data=pdf_file.read(),
                                    file_name=f"analysis_report_{dataset_name.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                    
                    with col2:
                        # Save processed data
                        processed_csv = processed_df.to_csv(index=False)
                        st.download_button(
                            label="📊 Download Cleaned Data",
                            data=processed_csv,
                            file_name=f"cleaned_{dataset_name.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    
                    # Save settings for future use
                    save_settings(settings)
                    
                except Exception as e:
                    st.error(f"❌ Error during analysis: {str(e)}")
                    st.exception(e)
    
    else:
        with tab1:
            st.info("👆 Please upload a dataset or select a sample to get started.")
            
            # Show supported formats
            st.subheader("📋 Supported File Formats")
            formats_df = pd.DataFrame([
                ["CSV", ".csv", "Comma-separated values"],
                ["Excel", ".xlsx, .xls", "Microsoft Excel files"],
                ["JSON", ".json", "JavaScript Object Notation"],
                ["Parquet", ".parquet", "Apache Parquet format"]
            ], columns=["Format", "Extensions", "Description"])
            st.dataframe(formats_df, use_container_width=True, hide_index=True)

if __name__ == "__main__":
    main()
