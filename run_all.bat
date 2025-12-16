@echo off
cd /d "C:\Users\pawan\etf_scanner"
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
