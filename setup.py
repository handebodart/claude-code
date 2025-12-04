#!/usr/bin/env python3
"""
Setup script for CSV API to Database tool
Installs all required dependencies
"""

import sys
import subprocess
import os


def print_header():
    """Print setup header"""
    print("=" * 60)
    print("CSV API to Database - Setup")
    print("=" * 60)
    print()


def check_python_version():
    """Check if Python version is compatible"""
    print("Checking Python version...")

    if sys.version_info < (3, 7):
        print("❌ Error: Python 3.7 or higher is required")
        print(f"   Your version: {sys.version}")
        sys.exit(1)

    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}")
    print()


def install_dependencies():
    """Install required Python packages"""
    print("Installing dependencies...")
    print()

    try:
        subprocess.check_call([
            sys.executable,
            '-m',
            'pip',
            'install',
            '-r',
            'requirements.txt',
            '--quiet'
        ])
        print("✅ All dependencies installed successfully")
        print()
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing dependencies: {e}")
        print()
        print("Try running manually:")
        print(f"  {sys.executable} -m pip install -r requirements.txt")
        sys.exit(1)


def create_folders():
    """Create necessary folders"""
    print("Creating folders...")

    folders = ['logs', 'reports']

    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"  📁 {folder}/")

    print()


def verify_config():
    """Check if config file exists"""
    print("Checking configuration...")

    if not os.path.exists('config.yaml'):
        print("⚠️  Warning: config.yaml not found")
        print("   A template has been created for you")
        print()
    else:
        print("✅ config.yaml found")
        print()


def print_next_steps():
    """Print next steps for user"""
    print("=" * 60)
    print("✅ Setup completed successfully!")
    print("=" * 60)
    print()
    print("📋 Next steps:")
    print()
    print("1. Edit config.yaml with your API details")
    print("   - Add your API URLs")
    print("   - Add authentication headers/tokens")
    print()
    print("2. Run the import:")
    print("   python3 run.py")
    print()
    print("3. Check your data:")
    print("   - Database: data.db")
    print("   - Reports: reports/ folder")
    print()
    print("💡 For more information, see README.md")
    print()


def main():
    """Main setup function"""
    print_header()
    check_python_version()
    install_dependencies()
    create_folders()
    verify_config()
    print_next_steps()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹️  Setup interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)
