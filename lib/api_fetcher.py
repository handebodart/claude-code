"""
API Fetcher Module
Handles fetching CSV data from API endpoints
"""

import logging
import time
import requests
import pandas as pd
from io import StringIO


class APIFetcher:
    """Fetches CSV data from API endpoints"""

    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger(__name__)

        # Get options
        options = config.get('options', {})
        self.timeout = options.get('request_timeout', 30)
        self.retry_on_failure = options.get('retry_on_failure', True)
        self.max_retries = options.get('max_retries', 3)

    def fetch_csv(self, endpoint):
        """
        Fetch CSV data from an API endpoint

        Args:
            endpoint (dict): Endpoint configuration with 'url', 'headers', etc.

        Returns:
            pandas.DataFrame: CSV data as DataFrame, or None on failure
        """
        url = endpoint.get('url')
        headers = endpoint.get('headers', {})
        endpoint_name = endpoint.get('name', 'unnamed')

        if not url:
            self.logger.error(f"No URL specified for endpoint {endpoint_name}")
            return None

        self.logger.info(f"Fetching CSV from: {url}")

        # Try with retries
        for attempt in range(1, self.max_retries + 1):
            try:
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=self.timeout
                )

                response.raise_for_status()

                # Parse CSV
                csv_data = StringIO(response.text)
                df = pd.read_csv(csv_data)

                self.logger.info(f"Successfully fetched {len(df)} rows from {endpoint_name}")
                return df

            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Attempt {attempt}/{self.max_retries} failed: {e}")

                if attempt < self.max_retries and self.retry_on_failure:
                    wait_time = 2 ** attempt  # Exponential backoff
                    self.logger.info(f"Retrying in {wait_time} seconds...")
                    time.sleep(wait_time)
                else:
                    self.logger.error(f"Failed to fetch from {endpoint_name} after {attempt} attempts")
                    return None

            except pd.errors.ParserError as e:
                self.logger.error(f"Failed to parse CSV from {endpoint_name}: {e}")
                return None

            except Exception as e:
                self.logger.error(f"Unexpected error fetching {endpoint_name}: {e}")
                return None

        return None

    def fetch_all(self, endpoints):
        """
        Fetch CSV data from multiple endpoints

        Args:
            endpoints (list): List of endpoint configurations

        Returns:
            dict: Dictionary mapping endpoint names to DataFrames
        """
        results = {}

        for endpoint in endpoints:
            endpoint_name = endpoint.get('name', 'unnamed')
            df = self.fetch_csv(endpoint)

            if df is not None:
                results[endpoint_name] = df

        return results
