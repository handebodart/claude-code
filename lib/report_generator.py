"""
Report Generator Module
Generates reports from database data
"""

import os
import logging
from datetime import datetime
from pathlib import Path
import pandas as pd


class ReportGenerator:
    """Generates reports from database data"""

    def __init__(self, config, database):
        self.config = config
        self.db = database
        self.logger = logging.getLogger(__name__)

        # Get report settings
        report_config = config.get('reports', {})
        self.output_folder = report_config.get('output_folder', 'reports')
        self.formats = report_config.get('formats', ['csv'])
        self.include_summary = report_config.get('include_summary', True)
        self.include_charts = report_config.get('include_charts', False)

        # Create output folder
        os.makedirs(self.output_folder, exist_ok=True)

    def generate_all_reports(self):
        """Generate reports for all tables in database"""
        self.logger.info("Generating reports for all tables")

        table_names = self.db.get_table_names()
        if not table_names:
            self.logger.warning("No tables found in database")
            return []

        report_paths = []

        # Create timestamp for report batch
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        batch_folder = os.path.join(self.output_folder, timestamp)
        os.makedirs(batch_folder, exist_ok=True)

        # Generate report for each table
        for table_name in table_names:
            self.logger.info(f"Generating report for table: {table_name}")

            try:
                paths = self.generate_table_report(table_name, batch_folder)
                report_paths.extend(paths)
            except Exception as e:
                self.logger.error(f"Error generating report for {table_name}: {e}")

        # Generate summary report
        if self.include_summary and len(table_names) > 0:
            try:
                summary_path = self.generate_summary_report(batch_folder)
                report_paths.append(summary_path)
            except Exception as e:
                self.logger.error(f"Error generating summary report: {e}")

        self.logger.info(f"Generated {len(report_paths)} report files")
        return report_paths

    def generate_table_report(self, table_name, output_folder=None):
        """Generate report for a specific table"""
        if output_folder is None:
            output_folder = self.output_folder

        paths = []

        # Get data
        df = self.db.get_table_data(table_name)
        if df is None or len(df) == 0:
            self.logger.warning(f"No data found for table {table_name}")
            return paths

        # Remove internal columns
        if '_imported_at' in df.columns:
            df_export = df.drop(columns=['_imported_at'])
        else:
            df_export = df

        # Generate reports in requested formats
        base_filename = f"{table_name}_report"

        if 'csv' in self.formats:
            csv_path = os.path.join(output_folder, f"{base_filename}.csv")
            df_export.to_csv(csv_path, index=False)
            paths.append(csv_path)
            self.logger.info(f"CSV report saved: {csv_path}")

        if 'excel' in self.formats:
            try:
                excel_path = os.path.join(output_folder, f"{base_filename}.xlsx")
                df_export.to_excel(excel_path, index=False, sheet_name=table_name[:31])
                paths.append(excel_path)
                self.logger.info(f"Excel report saved: {excel_path}")
            except ImportError:
                self.logger.warning("openpyxl not installed, skipping Excel export")

        if 'html' in self.formats:
            html_path = os.path.join(output_folder, f"{base_filename}.html")
            self._generate_html_report(df, table_name, html_path)
            paths.append(html_path)
            self.logger.info(f"HTML report saved: {html_path}")

        return paths

    def _generate_html_report(self, df, table_name, output_path):
        """Generate HTML report with styling"""
        # Get summary statistics
        summary = self.db.get_table_summary(table_name)

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Report: {table_name}</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .summary {{
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .summary h2 {{
            margin-top: 0;
            color: #2c3e50;
        }}
        .stat {{
            display: inline-block;
            margin: 10px 20px 10px 0;
        }}
        .stat-label {{
            font-weight: bold;
            color: #7f8c8d;
        }}
        .stat-value {{
            font-size: 24px;
            color: #2c3e50;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
            background-color: white;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        th {{
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
            position: sticky;
            top: 0;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ecf0f1;
        }}
        tr:hover {{
            background-color: #f8f9fa;
        }}
        .footer {{
            margin-top: 20px;
            text-align: center;
            color: #7f8c8d;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 {table_name}</h1>
        <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </div>
"""

        # Add summary section
        if summary:
            html += f"""
    <div class="summary">
        <h2>Summary</h2>
        <div class="stat">
            <div class="stat-label">Total Rows</div>
            <div class="stat-value">{summary.get('total_rows', 0):,}</div>
        </div>
        <div class="stat">
            <div class="stat-label">Columns</div>
            <div class="stat-value">{summary.get('column_count', 0)}</div>
        </div>
    </div>
"""

        # Add data table
        html += """
    <div style="overflow-x: auto;">
"""
        html += df.to_html(index=False, classes='data-table', border=0)
        html += """
    </div>
    <div class="footer">
        <p>CSV API to Database - Automated Report</p>
    </div>
</body>
</html>
"""

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(html)

    def generate_summary_report(self, output_folder=None):
        """Generate summary report of all tables"""
        if output_folder is None:
            output_folder = self.output_folder

        self.logger.info("Generating summary report")

        # Get all tables
        table_names = self.db.get_table_names()

        # Collect summaries
        summaries = []
        for table_name in table_names:
            summary = self.db.get_table_summary(table_name)
            if summary:
                summaries.append({
                    'Table': table_name,
                    'Rows': summary['total_rows'],
                    'Columns': summary['column_count']
                })

        # Create summary DataFrame
        summary_df = pd.DataFrame(summaries)

        # Get import history
        history_df = self.db.get_import_history()

        # Generate HTML summary
        html_path = os.path.join(output_folder, 'summary.html')

        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Database Summary Report</title>
    <style>
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .header {{
            background-color: #2c3e50;
            color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
        }}
        .section {{
            background-color: white;
            padding: 20px;
            border-radius: 5px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h2 {{
            color: #2c3e50;
            margin-top: 0;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
        }}
        th {{
            background-color: #3498db;
            color: white;
            padding: 12px;
            text-align: left;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ecf0f1;
        }}
        tr:hover {{
            background-color: #f8f9fa;
        }}
        .stats {{
            display: flex;
            gap: 20px;
            margin-bottom: 20px;
        }}
        .stat-card {{
            flex: 1;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .stat-value {{
            font-size: 36px;
            font-weight: bold;
            margin: 10px 0;
        }}
        .stat-label {{
            font-size: 14px;
            opacity: 0.9;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Database Summary Report</h1>
        <p>Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
    </div>

    <div class="stats">
        <div class="stat-card">
            <div class="stat-label">Total Tables</div>
            <div class="stat-value">{len(table_names)}</div>
        </div>
        <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <div class="stat-label">Total Rows</div>
            <div class="stat-value">{summary_df['Rows'].sum() if len(summary_df) > 0 else 0:,}</div>
        </div>
    </div>

    <div class="section">
        <h2>Tables Overview</h2>
"""
        html += summary_df.to_html(index=False, border=0)
        html += """
    </div>
"""

        if history_df is not None and len(history_df) > 0:
            html += """
    <div class="section">
        <h2>Recent Imports</h2>
"""
            # Show last 10 imports
            recent = history_df.head(10)
            html += recent.to_html(index=False, border=0)
            html += """
    </div>
"""

        html += """
</body>
</html>
"""

        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(html)

        self.logger.info(f"Summary report saved: {html_path}")
        return html_path
