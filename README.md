# CSV API to Database Automation Tool

A simple tool to automatically fetch CSV data from APIs and store it in a database with reporting capabilities.

**No coding required!** Just follow the steps below.

## What This Tool Does

1. **Fetches CSV data** from your API endpoints
2. **Saves it to a database** automatically
3. **Generates reports** from your data
4. **Can run on a schedule** (daily, hourly, etc.)

## Quick Start Guide

### Step 1: Install Python

This tool needs Python 3.7 or newer. Check if you have it:

```bash
python3 --version
```

If you don't have Python, download it from [python.org](https://www.python.org/downloads/)

### Step 2: Set Up the Tool

Run this command in your terminal (in this folder):

```bash
python3 setup.py
```

This installs everything needed automatically.

### Step 3: Configure Your APIs

Open the file `config.yaml` and add your API details. Example:

```yaml
api_endpoints:
  - name: "sales_data"
    url: "https://api.example.com/sales.csv"
    headers:
      Authorization: "Bearer YOUR_API_KEY_HERE"

  - name: "customer_data"
    url: "https://api.example.com/customers.csv"
    headers:
      Authorization: "Bearer YOUR_API_KEY_HERE"
```

Just replace the URLs and API keys with your actual values.

### Step 4: Run the Import

```bash
python3 run.py
```

That's it! Your data is now in the database.

## View Your Data

After importing, you'll find:
- **Database file**: `data.db` (contains all your data)
- **Reports folder**: `reports/` (contains generated reports)

## Generate Reports

The tool automatically creates:
- CSV reports for each dataset
- Summary statistics
- Combined reports

Reports are saved in the `reports/` folder with timestamps.

## Schedule Automatic Imports

### On Mac/Linux:

Add to crontab to run daily at 9 AM:

```bash
crontab -e
```

Add this line:
```
0 9 * * * cd /path/to/this/folder && python3 run.py
```

### On Windows:

Use Task Scheduler:
1. Open Task Scheduler
2. Create Basic Task
3. Set trigger (daily, hourly, etc.)
4. Action: Start a program
5. Program: `python3`
6. Arguments: `run.py`
7. Start in: `path/to/this/folder`

## Viewing Your Database

You can view the database using free tools:
- **DB Browser for SQLite** (recommended): https://sqlitebrowser.org/
- **Online viewer**: https://sqliteviewer.app/

## Configuration Options

Edit `config.yaml` to customize:

```yaml
# API endpoints
api_endpoints:
  - name: "dataset_name"
    url: "https://api.example.com/data.csv"
    headers:
      Authorization: "Bearer YOUR_KEY"
    # Optional: update frequency
    refresh_interval: "daily"

# Database settings
database:
  path: "data.db"

# Report settings
reports:
  output_folder: "reports"
  formats: ["csv", "html"]
  include_summary: true
```

## Troubleshooting

### "Python not found"
Install Python 3.7+ from python.org

### "Permission denied"
Run with `sudo` or as administrator

### "API request failed"
- Check your API URL
- Verify your API key/token
- Check your internet connection

### "CSV parsing error"
- Make sure the API returns valid CSV data
- Check if the CSV has headers

## Advanced: Custom Reports

Want custom reports? Edit `reports.yaml`:

```yaml
reports:
  - name: "monthly_summary"
    source: "sales_data"
    filters:
      date_column: "created_at"
      period: "last_30_days"
    aggregate:
      - column: "revenue"
        function: "sum"
      - column: "orders"
        function: "count"
```

## Need Help?

- Check the logs in `logs/` folder
- See example configurations in `examples/` folder
- Run `python3 run.py --help` for all options

## Files in This Project

- `run.py` - Main script to run imports and reports
- `setup.py` - Installation script
- `config.yaml` - Your API and database configuration
- `reports.yaml` - Report definitions (optional)
- `data.db` - SQLite database (created after first run)
- `reports/` - Generated reports folder
- `logs/` - Log files
