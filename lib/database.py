"""
Database Module
Handles database operations for storing CSV data
"""

import os
import logging
import sqlite3
from datetime import datetime
import pandas as pd
from sqlalchemy import create_engine, text


class Database:
    """Manages SQLite database for CSV data storage"""

    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)

        # Get database path
        db_config = config.get('database', {})
        self.db_path = db_config.get('path', 'data.db')
        self.keep_history = db_config.get('keep_history', True)

        # Create database connection
        self.engine = create_engine(f'sqlite:///{self.db_path}')
        self.logger.info(f"Database initialized: {self.db_path}")

        # Create metadata table
        self._init_metadata_table()

    def _init_metadata_table(self):
        """Initialize metadata table for tracking imports"""
        with self.engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS _import_metadata (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    table_name TEXT NOT NULL,
                    import_date TIMESTAMP NOT NULL,
                    row_count INTEGER,
                    source_endpoint TEXT
                )
            """))
            conn.commit()

    def _sanitize_table_name(self, name):
        """Sanitize table name to be SQL-safe"""
        # Replace invalid characters with underscore
        import re
        sanitized = re.sub(r'[^a-zA-Z0-9_]', '_', name)

        # Ensure it starts with a letter
        if not sanitized[0].isalpha():
            sanitized = 'tbl_' + sanitized

        return sanitized.lower()

    def import_csv_data(self, endpoint_name, dataframe):
        """
        Import CSV data into database

        Args:
            endpoint_name (str): Name of the endpoint/table
            dataframe (pandas.DataFrame): Data to import
        """
        table_name = self._sanitize_table_name(endpoint_name)

        self.logger.info(f"Importing {len(dataframe)} rows to table '{table_name}'")

        try:
            # Add import timestamp column
            dataframe['_imported_at'] = datetime.now()

            # Import data
            if self.keep_history:
                # Append to existing data (keep history)
                dataframe.to_sql(
                    table_name,
                    self.engine,
                    if_exists='append',
                    index=False
                )
            else:
                # Replace existing data (no history)
                dataframe.to_sql(
                    table_name,
                    self.engine,
                    if_exists='replace',
                    index=False
                )

            # Record metadata
            with self.engine.connect() as conn:
                conn.execute(
                    text("""
                        INSERT INTO _import_metadata
                        (table_name, import_date, row_count, source_endpoint)
                        VALUES (:table, :date, :count, :endpoint)
                    """),
                    {
                        'table': table_name,
                        'date': datetime.now(),
                        'count': len(dataframe),
                        'endpoint': endpoint_name
                    }
                )
                conn.commit()

            self.logger.info(f"Successfully imported data to '{table_name}'")

        except Exception as e:
            self.logger.error(f"Error importing data to '{table_name}': {e}")
            raise

    def get_table_names(self):
        """Get list of all data tables (excluding metadata)"""
        with self.engine.connect() as conn:
            result = conn.execute(text("""
                SELECT name FROM sqlite_master
                WHERE type='table' AND name NOT LIKE '_%'
                ORDER BY name
            """))
            return [row[0] for row in result]

    def get_table_data(self, table_name):
        """Get all data from a table"""
        try:
            return pd.read_sql_table(table_name, self.engine)
        except Exception as e:
            self.logger.error(f"Error reading table '{table_name}': {e}")
            return None

    def query(self, sql):
        """Execute a SQL query and return results as DataFrame"""
        try:
            return pd.read_sql_query(sql, self.engine)
        except Exception as e:
            self.logger.error(f"Error executing query: {e}")
            return None

    def get_import_history(self):
        """Get import history from metadata"""
        try:
            return pd.read_sql_query(
                "SELECT * FROM _import_metadata ORDER BY import_date DESC",
                self.engine
            )
        except Exception as e:
            self.logger.error(f"Error reading import history: {e}")
            return None

    def get_table_summary(self, table_name):
        """Get summary statistics for a table"""
        df = self.get_table_data(table_name)
        if df is None:
            return None

        summary = {
            'table_name': table_name,
            'total_rows': len(df),
            'columns': list(df.columns),
            'column_count': len(df.columns)
        }

        # Get numeric column stats
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            summary['numeric_summary'] = df[numeric_cols].describe().to_dict()

        return summary
