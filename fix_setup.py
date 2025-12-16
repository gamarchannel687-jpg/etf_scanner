import os
import subprocess
import sys

def install_packages():
    """सभी जरूरी पैकेजेस इंस्टॉल करें"""
    packages = [
        'yfinance==0.2.28',
        'pandas==2.0.3', 
        'streamlit==1.28.0',
        'plotly==5.17.0',
        'requests==2.31.0',
        'beautifulsoup4==4.12.2',
        'python-dotenv==1.0.0',
        'pyyaml==6.0'
    ]
    
    for package in packages:
        print(f"Installing {package}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def create_missing_files():
    """मिसिंग फाइल्स बनाएं"""
    
    # utils.py बनाएं
    utils_code = '''
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import yaml
import os

def load_config():
    config_path = "C:/Users/pawan/etf_scanner/config/settings.yaml"
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return yaml.safe_load(f)
    return {}

def log_message(msg, level="INFO"):
    print(f"{level}: {msg}")
'''
    
    # settings.yaml बनाएं
    settings_yaml = '''
scanner:
  update_interval: 300
  max_etfs: 50
  
trading:
  stop_loss: 0.5
  target: 1.0
'''
    
    # फाइल्स लिखें
    os.makedirs("C:/Users/pawan/etf_scanner/src", exist_ok=True)
    os.makedirs("C:/Users/pawan/etf_scanner/config", exist_ok=True)
    
    with open("C:/Users/pawan/etf_scanner/src/utils.py", "w") as f:
        f.write(utils_code)
    
    with open("C:/Users/pawan/etf_scanner/config/settings.yaml", "w") as f:
        f.write(settings_yaml)
    
    with open("C:/Users/pawan/etf_scanner/src/__init__.py", "w") as f:
        f.write("")
    
    print("Missing files created!")

def fix_dashboard():
    """dashboard.py में json import ठीक करें"""
    dashboard_path = "C:/Users/pawan/etf_scanner/src/dashboard.py"
    
    with open(dashboard_path, "r") as f:
        lines = f.readlines()
    
    # पहली 10 लाइन्स में json import चेक करें
    import_lines = []
    for i, line in enumerate(lines[:10]):
        if 'import json' in line:
            return  # पहले से है
    
    # json import ऐड करें
    for i, line in enumerate(lines):
        if 'import numpy as np' in line:
            lines.insert(i+1, 'import json  # ऐड किया\n')
            break
    
    with open(dashboard_path, "w") as f:
        f.writelines(lines)
    
    print("Dashboard fixed!")

if __name__ == "__main__":
    print("Fixing ETF Scanner setup...")
    create_missing_files()
    fix_dashboard()
    print("\nNow run: pip install -r requirements.txt")
    print("Then run: python src/data_fetcher.py")