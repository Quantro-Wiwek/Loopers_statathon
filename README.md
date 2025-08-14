# Loopers Statathon - AI Data Analysis Tool

## 🚀 Overview
An AI-enhanced application for automated data preparation, estimation, and report generation with a web-based interface.

## 🛠️ Tech Stack
- **Frontend**: Streamlit (Web UI)
- **Data Processing**: Pandas, NumPy, scikit-learn, SciPy
- **Visualization**: Matplotlib, Seaborn
- **Reports**: ReportLab, Jinja2
- **Storage**: SQLite (optional)

## 📋 Features
- ✅ Upload CSV/Excel files via web interface
- ✅ Automatic data cleaning (missing values, outliers)
- ✅ Dynamic chart generation based on data types
- ✅ Comprehensive PDF report generation
- ✅ Download cleaned data and reports

## 🚀 Quick Start

1. **Install Dependencies**
```bash
pip install -r requirements.txt
```

2. **Run the Application**
```bash
streamlit run app.py
```

3. **Access the Web Interface**
Open your browser and go to: `http://localhost:8501`

## 📁 Project Structure
```
├── app.py              # Main Streamlit UI
├── processing.py       # Data cleaning & processing
├── report.py          # PDF report generation
├── database.py        # SQLite configuration
├── requirements.txt   # Dependencies
├── templates/         # HTML templates
└── tests/            # Test files
```

## 🎯 Usage
1. Upload your CSV/Excel file
2. Configure processing settings (imputation, outlier detection)
3. Click "Process Data & Generate Report"
4. Download your PDF report and cleaned data

## 📊 Supported Data Types
- Numeric data (continuous, discrete)
- Categorical data (text, labels)
- Mixed datasets with both types

## 📈 Generated Charts
- Distribution plots (histograms, pie charts)
- Relationship analysis (scatter plots)
- Comparative analysis (box plots)

## 🔧 Configuration Options
- **Missing Values**: Mean, Median, Mode imputation
- **Outliers**: Z-score or IQR detection methods
- **Reports**: Comprehensive PDF with statistics and visualizations

## 🏆 Team: Loopers
Built for Statathon 2025 - AI-powered data analysis made simple!
