@echo off
echo ========================================
echo ETF SCANNER - MARKET OPEN AUTO-START
echo ========================================
echo.
echo Will start automatically when market opens
echo Press Ctrl+C to stop
echo.

:check_time
REM Get current hour
for /f "tokens=1,2 delims=:." %%a in ("%time%") do set hour=%%a

REM Remove leading space if any
set hour=%hour: =%

REM Check if between 9 AM and 3 PM
if %hour% geq 9 if %hour% leq 15 (
    echo Market hours detected (%time%)
    echo Starting scanner...
    echo.
    python market_hours_scanner.py
    goto :end
) else (
    echo Current time: %time%
    echo Waiting for market hours (9:15 AM - 3:30 PM)...
    timeout /t 300 /nobreak > nul
    goto :check_time
)

:end
pause