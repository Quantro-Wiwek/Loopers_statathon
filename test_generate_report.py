# test_generate_report.py
import pandas as pd
from report import generate_report

def test_generate_report():
    df = pd.read_csv('sample_data.csv')
    logs = ['Test log: loaded sample data']
    pdf_path = generate_report(df, logs)
    assert pdf_path == 'report.pdf'
    print('PDF report generated:', pdf_path)

if __name__ == '__main__':
    test_generate_report()
