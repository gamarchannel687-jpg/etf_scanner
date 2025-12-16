import os
import sys

print("="*60)
print("FIXING ALL ETF SCANNER ISSUES")
print("="*60)

# 1. Fix market_hours_scanner.py import
print("\n1. Fixing market_hours_scanner.py...")
mhs_file = "market_hours_scanner.py"

if os.path.exists(mhs_file):
    with open(mhs_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix import
    content = content.replace("from scanner import ETFAutoScanner", 
                              "import sys\nsys.path.append('C:/Users/pawan/etf_scanner/src')\nfrom scanner import ETFAutoScanner")
    
    with open(mhs_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("   ✅ Fixed import in market_hours_scanner.py")
else:
    print("   ⚠️ market_hours_scanner.py not found")

# 2. Fix dashboard.py column name
print("\n2. Fixing dashboard.py column name...")
dashboard_file = "src/dashboard.py"

if os.path.exists(dashboard_file):
    with open(dashboard_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix 'etf' to 'symbol'
    content = content.replace("filtered_df['etf']", "filtered_df['symbol']")
    content = content.replace("df['etf']", "df['symbol']")
    
    with open(dashboard_file, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("   ✅ Fixed column name in dashboard.py")
else:
    print("   ⚠️ dashboard.py not found")

# 3. Create auto-run script
print("\n3. Creating auto-run scripts...")

# Create run_all.bat
bat_content = '''@echo off
cd /d "C:\\Users\\pawan\\etf_scanner"
echo Starting ETF Scanner System...
echo.

:menu
cls
echo ================================
echo ETF SCANNER - AUTO LAUNCHER
echo ================================
echo.
echo 1. Download Historical Data
echo 2. Run Scanner Now
echo 3. Launch Dashboard
echo 4. Exit
echo.
set /p choice="Enter choice (1-4): "

if "%choice%"=="1" goto historical
if "%choice%"=="2" goto scanner
if "%choice%"=="3" goto dashboard
if "%choice%"=="4" goto end

:historical
python src/data_fetcher.py
pause
goto menu

:scanner
python src/scanner.py
pause
goto menu

:dashboard
start http://localhost:8501
timeout /t 2
streamlit run src/dashboard.py
goto menu

:end
exit
'''

with open("run_all.bat", 'w') as f:
    f.write(bat_content)
print("   ✅ Created run_all.bat")

# Create check_data.py
check_data_content = '''import os
import pandas as pd
from datetime import datetime

print("="*60)
print("ETF SCANNER - DATA STATUS CHECK")
print("="*60)

# Check folders
folders = ['data', 'data/historical', 'data/intraday', 'data/today', 'logs']
for folder in folders:
    path = f"C:/Users/pawan/etf_scanner/{folder}"
    if os.path.exists(path):
        print(f"✅ {folder}: Exists")
    else:
        print(f"❌ {folder}: Missing")

print("\\n" + "-"*60)

# Check historical data
hist_path = "C:/Users/pawan/etf_scanner/data/historical"
if os.path.exists(hist_path):
    hist_files = [f for f in os.listdir(hist_path) if f.endswith('.csv')]
    print(f"Historical data files: {len(hist_files)}")
    
    if hist_files:
        sample_file = os.path.join(hist_path, hist_files[0])
        try:
            df = pd.read_csv(sample_file, nrows=1)
            print(f"Sample file: {hist_files[0]}")
            print(f"Columns: {list(df.columns)}")
        except:
            print("Could not read sample file")
else:
    print("Historical data folder not found")

print("\\n" + "-"*60)

# Check latest scan results
latest_file = "C:/Users/pawan/etf_scanner/data/today/latest_scan.csv"
if os.path.exists(latest_file):
    df = pd.read_csv(latest_file)
    print(f"Latest scan results: {len(df)} signals")
    print(f"Last scan time: {df['scan_time'].iloc[0] if 'scan_time' in df.columns else 'N/A'}")
else:
    print("No scan results yet")

print("\\n" + "="*60)
print("✅ Data status check complete")
print("Run 'python src/scanner.py' to get new signals")
'''

with open("check_data.py", 'w') as f:
    f.write(check_data_content)
print("   ✅ Created check_data.py")

# Create auto_market_scanner.py
auto_scanner_content = '''import os
import sys
import time
from datetime import datetime, timedelta

sys.path.append("C:/Users/pawan/etf_scanner/src")

def is_market_open():
    """Check if market is open (IST)"""
    now_utc = datetime.utcnow()
    ist_offset = timedelta(hours=5, minutes=30)
    now_ist = now_utc + ist_offset
    
    # Weekends
    if now_ist.weekday() >= 5:
        return False
    
    # Market hours: 9:15 to 15:30 IST
    market_open = now_ist.replace(hour=9, minute=15, second=0, microsecond=0)
    market_close = now_ist.replace(hour=15, minute=30, second=0, microsecond=0)
    
    return market_open <= now_ist <= market_close

def main():
    print("="*60)
    print("ETF AUTO SCANNER - MARKET HOURS")
    print("="*60)
    
    while True:
        current_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
        time_str = current_time.strftime("%H:%M:%S")
        
        if is_market_open():
            print(f"\\n⏰ {time_str} IST - Market is OPEN")
            print("Running scanner...")
            
            # Run scanner
            os.system("python src/scanner.py --quick")
            
            # Wait 15 minutes
            print("\\nNext scan in 15 minutes...")
            for i in range(15 * 60):
                time.sleep(1)
                
        else:
            print(f"\\n⏰ {time_str} IST - Market is CLOSED")
            print("Next check in 5 minutes...")
            time.sleep(300)  # 5 minutes

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\\n\\n🛑 Scanner stopped by user")
'''

with open("auto_market_scanner.py", 'w') as f:
    f.write(auto_scanner_content)
print("   ✅ Created auto_market_scanner.py")

print("\\n" + "="*60)
print("ALL FIXES COMPLETE!")
print("="*60)
print("\\nNow you can run:")
print("1. run_all.bat - Main menu")
print("2. python src/scanner.py - Get signals")
print("3. streamlit run src/dashboard.py - View dashboard")