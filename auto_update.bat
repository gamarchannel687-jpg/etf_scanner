@echo off
echo Starting ETF Scanner Auto-Update...
echo.

cd C:\Users\pawan\etf_scanner

:loop
echo.
echo ========================================
echo ETF SCANNER AUTO-UPDATE
echo Time: %time%
echo ========================================
echo.

REM Check if market is open
python -c "
from datetime import datetime
now = datetime.now()
market_open = now.replace(hour=9, minute=15, second=0, microsecond=0)
market_close = now.replace(hour=15, minute=30, second=0, microsecond=0)
if market_open <= now <= market_close and now.weekday() < 5:
    print('Market is OPEN - Updating data...')
    import subprocess
    subprocess.run(['python', 'src/data_fetcher.py', '--intraday'])
    subprocess.run(['python', 'src/scanner.py', '--quick'])
else:
    print('Market is CLOSED - Next update at 9:15 AM')
"

REM Wait 15 minutes
timeout /t 900 /nobreak > nul

goto loop