# Quick Start Guide

Get started in 5 minutes! No coding experience needed.

## Step 1: Install Python

Check if you have Python 3.7 or newer:

```bash
python3 --version
```

If not installed, download from [python.org](https://www.python.org/downloads/)

## Step 2: Run Setup

Open your terminal in this folder and run:

```bash
python3 setup.py
```

This installs everything automatically.

## Step 3: Add Your API Details

Open `config.yaml` in any text editor (Notepad, TextEdit, etc.) and add your API information:

```yaml
api_endpoints:
  - name: "my_data"
    url: "https://api.yourwebsite.com/data.csv"
    headers:
      Authorization: "Bearer YOUR_API_KEY_HERE"
```

**How to find your API details:**

1. **URL**: The web address where your CSV data comes from
2. **Authorization**: Your API key or token (usually found in your account settings)

Common authorization formats:
- `Bearer YOUR_KEY` (most common)
- `Basic username:password`
- Custom headers like `X-API-Key: YOUR_KEY`

## Step 4: Run It!

```bash
python3 run.py
```

That's it! Your data is now:
- Stored in `data.db` database
- Available as reports in `reports/` folder

## View Your Data

### Option 1: View Reports (Easiest)

Open the HTML file in `reports/` folder with any web browser

### Option 2: View Database

Download **DB Browser for SQLite** (free):
- Website: https://sqlitebrowser.org/
- Open `data.db` file
- Browse your data, run queries, export to Excel

### Option 3: Use Python

```python
import sqlite3
import pandas as pd

# Connect to database
conn = sqlite3.connect('data.db')

# Read data
df = pd.read_sql("SELECT * FROM my_data", conn)

# Do analysis
print(df.describe())
```

## Automate It

### Run Every Day Automatically

**On Mac/Linux:**

```bash
crontab -e
```

Add this line to run daily at 9 AM:

```
0 9 * * * cd /full/path/to/this/folder && python3 run.py
```

**On Windows:**

1. Open "Task Scheduler"
2. Click "Create Basic Task"
3. Name it "CSV Import"
4. Set schedule (daily, hourly, etc.)
5. Action: "Start a program"
6. Program: `python3`
7. Arguments: `run.py`
8. Start in: `C:\path\to\this\folder`

## Common Issues

### "Python not found"

Install Python from python.org and try again

### "Permission denied"

Try: `sudo python3 setup.py`

### "API request failed"

Check:
- Is the URL correct?
- Is your API key valid?
- Are you connected to the internet?

### "No data found"

Make sure your API returns CSV format (comma-separated values)

## Examples

See the `examples/` folder for:
- `config_simple.yaml` - Basic setup
- `config_advanced.yaml` - Multiple APIs with different auth

## Need Help?

1. Check the full README.md
2. Look at log files in `logs/` folder
3. Make sure your API returns valid CSV data

## What's Next?

Once it's working:
- Add more API endpoints to `config.yaml`
- Schedule automatic imports
- Build custom reports
- Analyze your data with any tool that reads SQLite

**Remember:** You don't need to understand the code - just edit the config file and run the script!
