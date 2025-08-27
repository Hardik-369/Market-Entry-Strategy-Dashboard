#!/usr/bin/env python3
"""
Launcher script for Market Entry Strategy Dashboard Streamlit App
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = ['streamlit', 'plotly', 'pandas', 'yfinance']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"❌ Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        subprocess.run([sys.executable, '-m', 'pip', 'install'] + missing_packages)
    else:
        print("✅ All dependencies are installed")

def launch_streamlit():
    """Launch the Streamlit application"""
    print("🚀 Launching Market Entry Strategy Dashboard...")
    print("📝 The web interface will open in your browser")
    print("🔗 URL: http://localhost:8501")
    print("\n" + "="*50)
    
    try:
        # Launch Streamlit
        subprocess.run([
            sys.executable, '-m', 'streamlit', 'run', 'streamlit_app.py',
            '--server.port', '8501',
            '--server.address', 'localhost'
        ])
    except KeyboardInterrupt:
        print("\n👋 Shutting down Market Entry Strategy Dashboard")
    except Exception as e:
        print(f"❌ Error launching Streamlit: {e}")

def main():
    """Main launcher function"""
    print("🏢 Market Entry Strategy Dashboard Launcher")
    print("="*50)
    
    # Check if we're in the right directory
    if not Path('streamlit_app.py').exists():
        print("❌ streamlit_app.py not found!")
        print("Please run this script from the project root directory")
        return
    
    # Check dependencies
    check_dependencies()
    
    # Launch Streamlit
    launch_streamlit()

if __name__ == "__main__":
    main()