 
🎯 ETF SCANNER - COMPLETE SETUP GUIDE

📁 FOLDER STRUCTURE:
C:\Users\pawan\etf_scanner\
├── data/              # All downloaded data
├── logs/              # Scanner logs
├── backtest_results/  # Backtesting results
├── config/            # Configuration files
├── src/               # Python source code
├── requirements.txt   # Python libraries
├── run_scanner.bat    # One-click scanner
└── run_dashboard.bat  # Launch dashboard

🚀 HOW TO RUN:

STEP 1: Install Python (3.9 or above)
STEP 2: Install libraries:
   Open CMD as Administrator and run:
   cd C:\Users\pawan\etf_scanner
   pip install -r requirements.txt

STEP 3: Download data (first time only):
   cd C:\Users\pawan\etf_scanner\src
   python data_fetcher.py

STEP 4: Run scanner:
   Double-click run_scanner.bat

STEP 5: View results:
   Double-click run_dashboard.bat
   Open browser: http://localhost:8501

📊 FEATURES:
1. Automatic NSE/BSE data download
2. Intraday scanning (Morning Buy → Evening Sell)
3. Swing scanning (2-3 day holds)
4. False breakout trap detection
5. Auto-backtesting on historical data
6. Live dashboard with charts
7. Strategy performance tracking

⚠️ IMPORTANT NOTES:
- First run will take time to download historical data
- Internet connection required for live data
- Always verify signals before trading
- This is for educational purposes

📞 SUPPORT:
For issues or improvements, contact developer.

Happy Trading! 📈