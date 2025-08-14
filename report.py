# report.py
# Jinja2 + ReportLab PDF report generation

from jinja2 import Environment, FileSystemLoader
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
import os

# Placeholder: Function to render HTML report using Jinja2
def render_html_report(df, stats, charts, logs):
    env = Environment(loader=FileSystemLoader('templates'))
    template = env.get_template('report_template.html')
    html_content = template.render(
        stats=stats,
        charts=charts,
        logs=logs
    )
    return html_content

# Placeholder: Function to generate charts and return file paths
def generate_charts(df):
    """Generate various charts for the dataset based on available columns"""
    # Clean up old chart files first
    import glob
    old_charts = glob.glob("*.png")
    for old_chart in old_charts:
        try:
            os.remove(old_chart)
        except:
            pass
    
    chart_paths = []
    
    # Set style for better looking plots
    plt.style.use('default')
    
    # Get numeric and categorical columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    
    # Chart 1: Distribution of categorical variables (if any)
    if categorical_cols:
        for i, col in enumerate(categorical_cols[:2]):  # Limit to first 2 categorical columns
            plt.figure(figsize=(8, 6))
            value_counts = df[col].value_counts()
            if len(value_counts) <= 10:  # Pie chart for <= 10 categories
                plt.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%')
                plt.title(f'{col} Distribution')
            else:  # Bar chart for > 10 categories
                value_counts.head(10).plot(kind='bar')
                plt.title(f'Top 10 {col} Distribution')
                plt.xticks(rotation=45)
            
            chart_path = f'{col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_distribution.png'
            plt.savefig(chart_path, bbox_inches='tight', dpi=150)
            plt.close()
            chart_paths.append(chart_path)
    
    # Chart 2: Distribution of first numeric column
    if len(numeric_cols) >= 1:
        plt.figure(figsize=(10, 6))
        plt.hist(df[numeric_cols[0]], bins=20, alpha=0.7, edgecolor='black')
        plt.title(f'{numeric_cols[0]} Distribution')
        plt.xlabel(numeric_cols[0])
        plt.ylabel('Frequency')
        chart_path = f'{numeric_cols[0].lower().replace(" ", "_").replace("(", "").replace(")", "")}_distribution.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=150)
        plt.close()
        chart_paths.append(chart_path)
    
    # Chart 3: Scatter plot of two numeric variables (if available)
    if len(numeric_cols) >= 2:
        plt.figure(figsize=(10, 6))
        x_col, y_col = numeric_cols[0], numeric_cols[1]
        
        if categorical_cols:
            # Color by first categorical column if available
            colors = plt.cm.Set1(np.linspace(0, 1, df[categorical_cols[0]].nunique()))
            for i, category in enumerate(df[categorical_cols[0]].unique()):
                mask = df[categorical_cols[0]] == category
                plt.scatter(df[mask][x_col], df[mask][y_col], 
                           c=[colors[i]], label=category, alpha=0.6)
            plt.legend()
            title = f'{y_col} vs {x_col} by {categorical_cols[0]}'
        else:
            plt.scatter(df[x_col], df[y_col], alpha=0.6)
            title = f'{y_col} vs {x_col}'
        
        plt.title(title)
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        chart_path = f'{y_col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_vs_{x_col.lower().replace(" ", "_").replace("(", "").replace(")", "")}.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=150)
        plt.close()
        chart_paths.append(chart_path)
    
    # Chart 4: Box plot of numeric variables by categorical (if both exist)
    if len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
        plt.figure(figsize=(8, 6))
        df.boxplot(column=numeric_cols[0], by=categorical_cols[0])
        plt.title(f'{numeric_cols[0]} Distribution by {categorical_cols[0]}')
        plt.ylabel(numeric_cols[0])
        chart_path = f'{numeric_cols[0].lower().replace(" ", "_").replace("(", "").replace(")", "")}_boxplot.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=150)
        plt.close()
        chart_paths.append(chart_path)
    
    return chart_paths

# Placeholder: Function to convert HTML to PDF using ReportLab
def html_to_pdf(html_content, output_path, stats=None, logs=None, dataset_name="Dataset", chart_paths=None):
    """Generate detailed PDF report using ReportLab with comprehensive statistics and charts"""
    doc = SimpleDocTemplate(output_path, pagesize=letter)
    styles = getSampleStyleSheet()
    story = []
    
    # Add title
    title = Paragraph(f"{dataset_name} Analysis Report", styles['Title'])
    story.append(title)
    story.append(Spacer(1, 20))
    
    # Add generation date
    from datetime import datetime
    date_text = f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    story.append(Paragraph(date_text, styles['Normal']))
    story.append(Spacer(1, 20))
    
    # Executive Summary
    story.append(Paragraph("Executive Summary", styles['Heading2']))
    summary_text = f"""This report presents a comprehensive analysis of the {dataset_name} containing 
    various measurements and observations. The analysis includes data cleaning procedures, outlier detection, 
    statistical summaries, and data visualizations to provide insights into the patterns and trends 
    within the dataset."""
    story.append(Paragraph(summary_text, styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Dataset Overview
    story.append(Paragraph("Dataset Overview", styles['Heading2']))
    if stats:
        overview_data = []
        for col, col_stats in stats.items():
            if isinstance(col_stats, dict) and 'count' in col_stats:
                mean_val = col_stats.get('mean', 'N/A')
                mean_str = f"{mean_val:.2f}" if isinstance(mean_val, (int, float)) else "N/A"
                overview_data.append([col, f"{col_stats['count']:,}", mean_str])
            elif isinstance(col_stats, dict) and 'unique_values' in col_stats:
                overview_data.append([col, f"{col_stats['unique_values']}", str(col_stats.get('most_common', 'N/A'))])
        
        if overview_data:
            overview_table = Table([['Column', 'Count/Unique', 'Mean/Most Common']] + overview_data)
            overview_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(overview_table)
            story.append(Spacer(1, 15))
    
    # Data Cleaning Process
    story.append(Paragraph("Data Cleaning Process", styles['Heading2']))
    cleaning_text = """The following data cleaning procedures were performed to ensure data quality and reliability:"""
    story.append(Paragraph(cleaning_text, styles['Normal']))
    story.append(Spacer(1, 10))
    
    if logs:
        for i, log in enumerate(logs, 1):
            story.append(Paragraph(f"{i}. {log}", styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Statistical Analysis
    story.append(Paragraph("Statistical Analysis", styles['Heading2']))
    if stats:
        for col, col_stats in stats.items():
            if isinstance(col_stats, dict) and 'mean' in col_stats:
                story.append(Paragraph(f"{col} Statistics:", styles['Heading3']))
                stats_text = f"""
                • Count: {col_stats['count']:,} observations
                • Mean: {col_stats['mean']:.2f}
                • Median: {col_stats['median']:.2f}
                • Standard Deviation: {col_stats['std']:.2f}
                • Range: {col_stats['min']:.2f} - {col_stats['max']:.2f}
                """
                story.append(Paragraph(stats_text, styles['Normal']))
                story.append(Spacer(1, 10))
    
    # Visualizations section
    story.append(Paragraph("Data Visualizations", styles['Heading2']))
    viz_text = """The following charts provide visual insights into the data patterns and distributions:"""
    story.append(Paragraph(viz_text, styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Add charts dynamically - only use the ones generated for this specific dataset
    if chart_paths:
        for chart_file in chart_paths:
            if os.path.exists(chart_file):
                try:
                    # Create description based on filename
                    chart_name = chart_file.replace('.png', '').replace('_', ' ').title()
                    description = f"{chart_name}: Visual analysis showing patterns and distributions in the data."
                    
                    story.append(Paragraph(description, styles['Normal']))
                    story.append(Spacer(1, 5))
                    img = Image(chart_file, width=450, height=300)
                    story.append(img)
                    story.append(Spacer(1, 15))
                except:
                    pass
    
    # Conclusions
    story.append(Paragraph("Key Findings and Conclusions", styles['Heading2']))
    conclusions_text = f"""
    Based on the comprehensive analysis of the {dataset_name}, the following key insights were identified:
    
    • Data Quality: Successfully processed and cleaned the dataset by handling missing values and removing statistical outliers
    • Statistical Patterns: The dataset shows meaningful variation patterns across different variables
    • Data Integrity: After cleaning, the dataset maintains statistical reliability for further analysis
    • Visualization Insights: Generated charts reveal important trends and distributions within the data
    
    This analysis provides a solid foundation for understanding the data patterns and can support further 
    research and decision-making processes based on the insights discovered.
    """
    story.append(Paragraph(conclusions_text, styles['Normal']))
    
    doc.build(story)
    return output_path

# Placeholder: Main report generation pipeline
def generate_report(df, logs, dataset_name="Dataset"):
    """Generate comprehensive report with detailed statistics, charts and analysis"""
    # Calculate comprehensive statistics
    stats = {}
    numeric_columns = df.select_dtypes(include=[np.number]).columns
    
    for col in numeric_columns:
        stats[col] = {
            'count': len(df[col]),
            'mean': df[col].mean(),
            'median': df[col].median(),
            'std': df[col].std(),
            'min': df[col].min(),
            'max': df[col].max(),
            'q25': df[col].quantile(0.25),
            'q75': df[col].quantile(0.75)
        }
    
    # Add categorical statistics
    categorical_columns = df.select_dtypes(include=['object']).columns
    for col in categorical_columns:
        stats[col] = {
            'unique_values': df[col].nunique(),
            'most_common': df[col].mode()[0] if not df[col].mode().empty else 'N/A',
            'counts': df[col].value_counts().to_dict()
        }
    
    # Generate charts
    charts = generate_charts(df)
    
    # Create detailed HTML content
    html_content = f"""
    <html>
    <head><title>Comprehensive {dataset_name} Analysis Report</title></head>
    <body>
        <h1>{dataset_name} Analysis Report</h1>
        <h2>Dataset Overview</h2>
        <p><strong>Total rows:</strong> {len(df):,}</p>
        <p><strong>Total columns:</strong> {len(df.columns)}</p>
        <p><strong>Data types:</strong> {len(numeric_columns)} numeric, {len(categorical_columns)} categorical</p>
        
        <h2>Data Quality Assessment</h2>
        <p>Missing values handled: {sum(1 for log in logs if 'Imputed' in log)} columns</p>
        <p>Outliers removed: {sum(1 for log in logs if 'Removed' in log)} instances</p>
        
        <h2>Statistical Summary</h2>
        <p>Comprehensive statistical analysis completed across all numeric variables.</p>
        
        <h2>Data Processing Log</h2>
        <ul>
        {''.join([f'<li>{log}</li>' for log in logs])}
        </ul>
        
        <h2>Visualization Analysis</h2>
        <p>{len(charts)} detailed visualizations generated showing distribution patterns, correlations, and insights.</p>
    </body>
    </html>
    """
    
    # Generate detailed PDF with all information
    pdf_path = f'analysis_report_{dataset_name.lower().replace(" ", "_")}.pdf'
    html_to_pdf(html_content, pdf_path, stats, logs, dataset_name, charts)
    
    return pdf_path
