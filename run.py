#!/usr/bin/env python3
"""
CSV API to Database - Main Script
Fetches CSV data from APIs and stores in database with reporting
"""

import os
import sys
import yaml
import logging
import argparse
from datetime import datetime
from pathlib import Path

# Import our modules
from lib.api_fetcher import APIFetcher
from lib.database import Database
from lib.report_generator import ReportGenerator


def setup_logging(config):
    """Set up logging configuration"""
    log_folder = config.get('logging', {}).get('log_folder', 'logs')
    os.makedirs(log_folder, exist_ok=True)

    log_level = config.get('logging', {}).get('level', 'INFO')
    log_file = os.path.join(log_folder, f'import_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log')

    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


def load_config(config_file='config.yaml'):
    """Load configuration from YAML file"""
    if not os.path.exists(config_file):
        print(f"❌ Error: Config file '{config_file}' not found!")
        print(f"Please create {config_file} with your API settings.")
        print(f"See README.md for examples.")
        sys.exit(1)

    try:
        with open(config_file, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except Exception as e:
        print(f"❌ Error loading config file: {e}")
        sys.exit(1)


def main():
    """Main execution function"""
    parser = argparse.ArgumentParser(
        description='Fetch CSV data from APIs and import to database'
    )
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to config file (default: config.yaml)'
    )
    parser.add_argument(
        '--import-only',
        action='store_true',
        help='Only import data, skip report generation'
    )
    parser.add_argument(
        '--reports-only',
        action='store_true',
        help='Only generate reports, skip import'
    )
    parser.add_argument(
        '--endpoint',
        help='Only process specific endpoint by name'
    )

    args = parser.parse_args()

    # Load configuration
    config = load_config(args.config)
    logger = setup_logging(config)

    logger.info("=" * 60)
    logger.info("CSV API to Database - Starting")
    logger.info("=" * 60)

    # Initialize components
    db = Database(config)
    api_fetcher = APIFetcher(config)
    report_gen = ReportGenerator(config, db)

    # Get endpoints to process
    endpoints = config.get('api_endpoints', [])
    if not endpoints:
        logger.warning("No API endpoints configured!")
        print("⚠️  No API endpoints found in config.yaml")
        print("Please add your API endpoints. See README.md for examples.")
        return

    # Filter by specific endpoint if requested
    if args.endpoint:
        endpoints = [e for e in endpoints if e.get('name') == args.endpoint]
        if not endpoints:
            logger.error(f"Endpoint '{args.endpoint}' not found in config")
            print(f"❌ Endpoint '{args.endpoint}' not found")
            return

    # Import data from APIs
    if not args.reports_only:
        logger.info(f"Processing {len(endpoints)} endpoint(s)...")
        print(f"\n📥 Fetching data from {len(endpoints)} API endpoint(s)...")

        for idx, endpoint in enumerate(endpoints, 1):
            endpoint_name = endpoint.get('name', 'unnamed')
            logger.info(f"Processing endpoint {idx}/{len(endpoints)}: {endpoint_name}")
            print(f"\n[{idx}/{len(endpoints)}] Processing: {endpoint_name}")

            try:
                # Fetch CSV data
                csv_data = api_fetcher.fetch_csv(endpoint)

                if csv_data is None:
                    logger.error(f"Failed to fetch data from {endpoint_name}")
                    print(f"  ❌ Failed to fetch data")
                    continue

                logger.info(f"Successfully fetched {len(csv_data)} rows")
                print(f"  ✅ Fetched {len(csv_data)} rows")

                # Save to database
                db.import_csv_data(endpoint_name, csv_data)
                logger.info(f"Successfully imported data to database")
                print(f"  ✅ Imported to database")

            except Exception as e:
                logger.error(f"Error processing {endpoint_name}: {e}", exc_info=True)
                print(f"  ❌ Error: {e}")
                continue

        print(f"\n✅ Data import completed!")

    # Generate reports
    if not args.import_only:
        logger.info("Generating reports...")
        print(f"\n📊 Generating reports...")

        try:
            report_paths = report_gen.generate_all_reports()

            if report_paths:
                print(f"\n✅ Reports generated successfully!")
                print(f"\nReports saved to:")
                for path in report_paths:
                    print(f"  📄 {path}")
            else:
                print(f"\n⚠️  No reports generated (no data in database)")

        except Exception as e:
            logger.error(f"Error generating reports: {e}", exc_info=True)
            print(f"❌ Error generating reports: {e}")

    logger.info("=" * 60)
    logger.info("CSV API to Database - Completed")
    logger.info("=" * 60)

    print(f"\n✅ All done!")
    print(f"\n💡 Tips:")
    print(f"  - View data: Open 'data.db' with DB Browser for SQLite")
    print(f"  - View reports: Check the 'reports/' folder")
    print(f"  - View logs: Check the 'logs/' folder")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        logging.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)
