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

# Enhanced function to generate professional charts and return file paths
def generate_charts(df):
    """Generate professional charts for the dataset with enhanced visualization"""
    # Clean up old chart files first
    import glob
    old_charts = glob.glob("*.png")
    for old_chart in old_charts:
        try:
            os.remove(old_chart)
        except:
            pass
    
    chart_paths = []
    
    # Set professional style
    plt.style.use('seaborn-v0_8')
    sns.set_palette("husl")
    
    # Get numeric and categorical columns
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
    date_cols = []
    
    # Detect date/time columns including month names
    for col in df.columns:
        col_lower = col.lower()
        if any(keyword in col_lower for keyword in ['date', 'time', 'month', 'year', 'day', 'week']):
            date_cols.append(col)
        # Check if column contains month names
        elif df[col].dtype == 'object':
            sample_values = df[col].dropna().astype(str).str.lower().unique()[:10]
            months = ['january', 'february', 'march', 'april', 'may', 'june',
                     'july', 'august', 'september', 'october', 'november', 'december',
                     'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']
            if any(month in ' '.join(sample_values) for month in months):
                date_cols.append(col)
    
    # Chart 1: Enhanced categorical distribution with month ordering
    if categorical_cols:
        for i, col in enumerate(categorical_cols[:2]):
            plt.figure(figsize=(12, 8))
            value_counts = df[col].value_counts()
            
            # Special handling for month data
            if col in date_cols or any(month in str(value_counts.index).lower() 
                                    for month in ['jan', 'feb', 'mar', 'apr', 'may', 'jun',
                                                'jul', 'aug', 'sep', 'oct', 'nov', 'dec']):
                # Order months correctly
                month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                              'July', 'August', 'September', 'October', 'November', 'December']
                
                # Try to reorder if months are detected
                try:
                    ordered_counts = []
                    for month in month_order:
                        for idx in value_counts.index:
                            if month.lower() in str(idx).lower() or month[:3].lower() in str(idx).lower():
                                ordered_counts.append((month, value_counts[idx]))
                                break
                    
                    if ordered_counts:
                        months, values = zip(*ordered_counts)
                        plt.figure(figsize=(14, 8))
                        bars = plt.bar(months, values, color=sns.color_palette("viridis", len(months)))
                        plt.title(f'{col} Distribution by Month', fontsize=16, fontweight='bold', pad=20)
                        plt.xlabel('Month', fontsize=14)
                        plt.ylabel('Count', fontsize=14)
                        plt.xticks(rotation=45)
                        
                        # Add value labels on bars
                        for bar, value in zip(bars, values):
                            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(values)*0.01,
                                   f'{value:,}', ha='center', va='bottom', fontweight='bold')
                        
                        plt.grid(axis='y', alpha=0.3)
                        chart_path = f'{col.lower().replace(" ", "_")}_monthly_distribution.png'
                        plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
                        plt.close()
                        chart_paths.append(chart_path)
                        continue
                except:
                    pass
            
            # Regular categorical chart
            if len(value_counts) <= 10:
                colors = sns.color_palette("Set3", len(value_counts))
                plt.pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%',
                       colors=colors, startangle=90)
                plt.title(f'{col} Distribution', fontsize=16, fontweight='bold', pad=20)
            else:
                bars = plt.bar(range(len(value_counts.head(10))), value_counts.head(10).values,
                              color=sns.color_palette("viridis", 10))
                plt.title(f'Top 10 {col} Distribution', fontsize=16, fontweight='bold', pad=20)
                plt.xlabel(col, fontsize=14)
                plt.ylabel('Count', fontsize=14)
                plt.xticks(range(len(value_counts.head(10))), value_counts.head(10).index, rotation=45)
                
                # Add value labels
                for bar, value in zip(bars, value_counts.head(10).values):
                    plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + max(value_counts.head(10).values)*0.01,
                           f'{value:,}', ha='center', va='bottom', fontweight='bold')
                plt.grid(axis='y', alpha=0.3)
            
            chart_path = f'{col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_distribution.png'
            plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
            plt.close()
            chart_paths.append(chart_path)
    
    
    # Chart 2: Enhanced distribution of numeric columns with professional styling
    if len(numeric_cols) >= 1:
        for i, col in enumerate(numeric_cols[:2]):  # Show top 2 numeric columns
            plt.figure(figsize=(12, 8))
            
            # Create subplot with histogram and box plot
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 10), height_ratios=[3, 1])
            
            # Histogram with KDE
            data = df[col].dropna()
            ax1.hist(data, bins=30, alpha=0.7, edgecolor='black', color='skyblue', density=True)
            
            # Add KDE curve
            try:
                from scipy import stats
                kde = stats.gaussian_kde(data)
                x_range = np.linspace(data.min(), data.max(), 100)
                ax1.plot(x_range, kde(x_range), color='red', linewidth=2, label='KDE')
                ax1.legend()
            except:
                pass
            
            ax1.set_title(f'{col} Distribution Analysis', fontsize=16, fontweight='bold', pad=20)
            ax1.set_xlabel(col, fontsize=14)
            ax1.set_ylabel('Density', fontsize=14)
            ax1.grid(alpha=0.3)
            
            # Box plot
            ax2.boxplot(data, vert=False, patch_artist=True, 
                       boxprops=dict(facecolor='lightblue', alpha=0.7))
            ax2.set_xlabel(col, fontsize=14)
            ax2.set_title('Box Plot (Outlier Detection)', fontsize=12)
            ax2.grid(alpha=0.3)
            
            plt.tight_layout()
            chart_path = f'{col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_detailed_distribution.png'
            plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
            plt.close()
            chart_paths.append(chart_path)
    
    # Chart 3: Enhanced correlation heatmap
    if len(numeric_cols) >= 2:
        plt.figure(figsize=(12, 10))
        correlation_matrix = df[numeric_cols].corr()
        
        # Create heatmap with better styling
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
        sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='RdBu_r', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8}, fmt='.2f')
        
        plt.title('Correlation Matrix Heatmap', fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        chart_path = 'correlation_heatmap.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        chart_paths.append(chart_path)
    
    # Chart 4: Enhanced scatter plot with trend line
    if len(numeric_cols) >= 2:
        plt.figure(figsize=(12, 8))
        x_col, y_col = numeric_cols[0], numeric_cols[1]
        
        # Create scatter plot
        if categorical_cols:
            # Color by first categorical column if available
            for i, category in enumerate(df[categorical_cols[0]].unique()[:8]):  # Limit to 8 categories
                mask = df[categorical_cols[0]] == category
                plt.scatter(df[mask][x_col], df[mask][y_col], 
                           label=str(category)[:15] + '...' if len(str(category)) > 15 else str(category), 
                           alpha=0.7, s=50)
            plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
            title = f'{y_col} vs {x_col} by {categorical_cols[0]}'
        else:
            plt.scatter(df[x_col], df[y_col], alpha=0.7, s=50, color='steelblue')
            title = f'{y_col} vs {x_col}'
        
        # Add trend line
        try:
            z = np.polyfit(df[x_col].dropna(), df[y_col].dropna(), 1)
            p = np.poly1d(z)
            plt.plot(df[x_col], p(df[x_col]), "r--", alpha=0.8, linewidth=2, label='Trend Line')
            if not categorical_cols:
                plt.legend()
        except:
            pass
        
        plt.title(title, fontsize=16, fontweight='bold', pad=20)
        plt.xlabel(x_col, fontsize=14)
        plt.ylabel(y_col, fontsize=14)
        plt.grid(alpha=0.3)
        chart_path = f'{y_col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_vs_{x_col.lower().replace(" ", "_").replace("(", "").replace(")", "")}_enhanced.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        chart_paths.append(chart_path)
    
    # Chart 5: Enhanced box plot analysis
    if len(numeric_cols) >= 1 and len(categorical_cols) >= 1:
        plt.figure(figsize=(14, 8))
        
        # Use seaborn for better box plots
        sns.boxplot(data=df, x=categorical_cols[0], y=numeric_cols[0], palette="Set2")
        plt.title(f'{numeric_cols[0]} Distribution by {categorical_cols[0]}', fontsize=16, fontweight='bold', pad=20)
        plt.xlabel(categorical_cols[0], fontsize=14)
        plt.ylabel(numeric_cols[0], fontsize=14)
        plt.xticks(rotation=45)
        plt.grid(axis='y', alpha=0.3)
        
        chart_path = f'{numeric_cols[0].lower().replace(" ", "_").replace("(", "").replace(")", "")}_boxplot_enhanced.png'
        plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
        plt.close()
        chart_paths.append(chart_path)
    
    # Chart 6: Time series analysis if date columns exist
    if date_cols and numeric_cols:
        for date_col in date_cols[:1]:  # Process first date column
            for num_col in numeric_cols[:1]:  # Process first numeric column
                plt.figure(figsize=(14, 8))
                
                # Aggregate data by date/month
                if df[date_col].dtype == 'object':
                    # Group by categorical date (like month names)
                    grouped = df.groupby(date_col)[num_col].agg(['mean', 'count']).reset_index()
                    
                    # Order months if they are month names
                    month_order = ['January', 'February', 'March', 'April', 'May', 'June',
                                  'July', 'August', 'September', 'October', 'November', 'December']
                    
                    # Try to order months
                    try:
                        ordered_data = []
                        for month in month_order:
                            for _, row in grouped.iterrows():
                                if month.lower() in str(row[date_col]).lower() or month[:3].lower() in str(row[date_col]).lower():
                                    ordered_data.append(row)
                                    break
                        
                        if ordered_data:
                            ordered_df = pd.DataFrame(ordered_data)
                            plt.plot(range(len(ordered_df)), ordered_df['mean'], marker='o', 
                                   linewidth=3, markersize=8, color='steelblue')
                            plt.xticks(range(len(ordered_df)), [str(x)[:10] for x in ordered_df[date_col]], rotation=45)
                            plt.title(f'{num_col} Trend Over {date_col}', fontsize=16, fontweight='bold', pad=20)
                            plt.xlabel(date_col, fontsize=14)
                            plt.ylabel(f'Average {num_col}', fontsize=14)
                            plt.grid(alpha=0.3)
                            
                            chart_path = f'{num_col.lower().replace(" ", "_")}_timeseries.png'
                            plt.savefig(chart_path, bbox_inches='tight', dpi=300, facecolor='white')
                            plt.close()
                            chart_paths.append(chart_path)
                    except:
                        pass
    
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
    
    # Visualizations section with enhanced layout
    story.append(Paragraph("Enhanced Data Visualizations", styles['Heading2']))
    viz_text = """The following professional charts provide comprehensive visual insights into data patterns, 
    distributions, correlations, and trends. Each visualization is optimized for clarity and statistical accuracy."""
    story.append(Paragraph(viz_text, styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Add charts dynamically with better descriptions
    if chart_paths:
        chart_counter = 1
        for chart_file in chart_paths:
            if os.path.exists(chart_file):
                try:
                    # Create detailed description based on filename
                    chart_name = chart_file.replace('.png', '').replace('_', ' ').title()
                    
                    # Enhanced descriptions for specific chart types
                    if 'monthly' in chart_file or 'timeseries' in chart_file:
                        description = f"Chart {chart_counter}: {chart_name} - Time-based analysis showing seasonal patterns and trends across months with proper chronological ordering."
                    elif 'correlation' in chart_file:
                        description = f"Chart {chart_counter}: {chart_name} - Statistical correlation analysis revealing relationships between numeric variables using color-coded heatmap visualization."
                    elif 'distribution' in chart_file:
                        description = f"Chart {chart_counter}: {chart_name} - Statistical distribution analysis with histogram, density curve, and outlier detection via box plot."
                    elif 'boxplot' in chart_file:
                        description = f"Chart {chart_counter}: {chart_name} - Comparative analysis showing distribution differences across categories with quartile visualization."
                    elif 'enhanced' in chart_file:
                        description = f"Chart {chart_counter}: {chart_name} - Scatter plot analysis with trend line regression and categorical grouping for pattern identification."
                    else:
                        description = f"Chart {chart_counter}: {chart_name} - Visual analysis showing patterns and distributions in the data."
                    
                    story.append(Paragraph(description, styles['Heading3']))
                    story.append(Spacer(1, 5))
                    
                    # Larger, higher quality images
                    img = Image(chart_file, width=500, height=350)
                    story.append(img)
                    story.append(Spacer(1, 20))
                    chart_counter += 1
                except Exception as e:
                    print(f"Error adding chart {chart_file}: {e}")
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
