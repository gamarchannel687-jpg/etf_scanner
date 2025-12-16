import yfinance as yf
import pandas as pd
import os
import time
from datetime import datetime, timedelta
import json
import schedule
from src.scanner import ETFAutoScanner

class MarketHoursScanner:
    def __init__(self):
        self.data_path = "C:/Users/pawan/etf_scanner/data"
        self.running = False
        self.scanner = ETFAutoScanner()
        
    def is_market_open(self):
        """Check if market is open RIGHT NOW (IST)"""
        # Current UTC
        now_utc = datetime.utcnow()
        
        # Convert to IST (UTC+5:30)
        ist_offset = timedelta(hours=5, minutes=30)
        now_ist = now_utc + ist_offset
        
        print(f"Current IST Time: {now_ist.strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Weekends
        if now_ist.weekday() >= 5:
            print("Market closed: Weekend")
            return False
        
        # Market hours: 9:15 to 15:30 IST
        market_open = now_ist.replace(hour=9, minute=15, second=0, microsecond=0)
        market_close = now_ist.replace(hour=15, minute=30, second=0, microsecond=0)
        
        is_open = market_open <= now_ist <= market_close
        
        if is_open:
            mins_left = (market_close - now_ist).seconds // 60
            print(f"Market OPEN - Closes in {mins_left} minutes")
        else:
            if now_ist < market_open:
                mins_to_open = (market_open - now_ist).seconds // 60
                print(f"Market CLOSED - Opens in {mins_to_open} minutes")
            else:
                print("Market CLOSED for today")
        
        return is_open
    
    def fetch_intraday_data(self):
        """15-min intraday data fetch करें"""
        if not self.is_market_open():
            print("Skipping intraday fetch: Market closed")
            return False
        
        print("\n📥 FETCHING INTRADAY DATA (15-min)...")
        
        etfs = ["NIFTYBEES", "BANKBEES", "GOLDBEES", "JUNIORBEES", "ITBEES"]
        
        for symbol in etfs:
            try:
                ticker = yf.Ticker(f"{symbol}.NS")
                
                # Last 1 day की intraday data (15-min intervals)
                data = ticker.history(period="1d", interval="15m")
                
                if not data.empty:
                    # Save
                    file_path = f"{self.data_path}/intraday/{symbol}_latest.csv"
                    data.to_csv(file_path)
                    
                    # Also save with timestamp
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
                    file_path2 = f"{self.data_path}/intraday/{symbol}_{timestamp}.csv"
                    data.to_csv(file_path2)
                    
                    print(f"  ✅ {symbol}: {len(data)} records, Latest: {data.index[-1].strftime('%H:%M')}")
                else:
                    print(f"  ⚠️ {symbol}: No data")
                    
            except Exception as e:
                print(f"  ❌ {symbol}: Error - {e}")
            
            time.sleep(1)  # Rate limiting
        
        return True
    
    def run_scan(self):
        """Complete scan run करें"""
        print("\n🔍 RUNNING ETF SCAN...")
        
        # First fetch latest intraday data
        self.fetch_intraday_data()
        
        # Then run scanner
        results = self.scanner.run_complete_scan()
        
        if not results.empty:
            print("\n🎯 SCAN COMPLETE - TOP SIGNALS:")
            print("="*60)
            
            # FIXED: Use 'target' instead of 'target_price'
            for _, row in results.head(5).iterrows():
                gain_pct = ((row['target']/row['entry_price'])-1)*100
                print(f"{row['symbol']:12} | {row['action']:4} | "
                      f"Entry: Rs{row['entry_price']:7.2f} | "
                      f"Target: Rs{row['target']:7.2f} (+{gain_pct:.1f}%) | "
                      f"Conf: {row['confidence']:.0f}%")
        
        return results
    
    def start_auto_mode(self, scan_interval=15):
        """Automatic mode start करें"""
        print("\n🚀 STARTING AUTO SCANNER")
        print("="*60)
        print("Will scan every 15 minutes during market hours")
        print("Press Ctrl+C to stop")
        print("="*60)
        
        self.running = True
        
        # Schedule scans every X minutes
        schedule.every(scan_interval).minutes.do(self.run_scan)
        
        # Initial scan
        print("\n▶️ INITIAL SCAN:")
        self.run_scan()
        
        # Main loop
        scan_count = 1
        try:
            while self.running:
                # Run scheduled tasks
                schedule.run_pending()
                
                # Show status every minute
                current_time = datetime.utcnow() + timedelta(hours=5, minutes=30)
                if current_time.second < 5:  # Every minute
                    print(f"\n⏰ {current_time.strftime('%H:%M:%S')} IST - "
                          f"Scanner running... (Scan #{scan_count})")
                    scan_count += 1
                
                time.sleep(1)
                
        except KeyboardInterrupt:
            print("\n\n🛑 Scanner stopped by user")
            self.running = False
    
    def check_market_schedule(self):
        """आज के market schedule दिखाएं"""
        today = datetime.utcnow() + timedelta(hours=5, minutes=30)
        
        print("\n📅 TODAY'S MARKET SCHEDULE:")
        print("="*60)
        print(f"Date: {today.strftime('%A, %d %B %Y')}")
        print(f"Current IST: {today.strftime('%H:%M:%S')}")
        
        if today.weekday() >= 5:
            print("Status: ❌ CLOSED (Weekend)")
            print(f"Next trading day: Monday")
        else:
            market_open = today.replace(hour=9, minute=15, second=0, microsecond=0)
            market_close = today.replace(hour=15, minute=30, second=0, microsecond=0)
            
            if today < market_open:
                mins = (market_open - today).seconds // 60
                print(f"Status: ⏳ PRE-MARKET")
                print(f"Opens at: 09:15 AM ({mins} minutes from now)")
            elif today > market_close:
                print(f"Status: ❌ CLOSED")
                print(f"Closed at: 15:30 PM")
            else:
                mins = (market_close - today).seconds // 60
                print(f"Status: ✅ OPEN")
                print(f"Closes at: 15:30 PM ({mins} minutes remaining)")
        
        print("="*60)

def main():
    """Main function"""
    print("="*60)
    print("MARKET HOURS ETF SCANNER")
    print("="*60)
    
    scanner = MarketHoursScanner()
    
    # Always show market status
    scanner.check_market_schedule()
    
    print("\n📋 OPTIONS:")
    print("1. Run single scan now")
    print("2. Start auto-scan (15-min intervals during market hours)")
    print("3. Fetch intraday data only")
    print("4. Check scanner status")
    print("5. Exit")
    
    choice = input("\nEnter choice (1-5): ").strip()
    
    if choice == "1":
        scanner.run_scan()
        
    elif choice == "2":
        scanner.start_auto_mode(scan_interval=15)
        
    elif choice == "3":
        if scanner.is_market_open():
            scanner.fetch_intraday_data()
        else:
            print("❌ Market is closed. Intraday data only available 9:15 AM - 3:30 PM IST")
            
    elif choice == "4":
        print("\n📊 SCANNER STATUS:")
        print("-"*40)
        
        # Check data files
        intraday_path = "C:/Users/pawan/etf_scanner/data/intraday"
        if os.path.exists(intraday_path):
            data_files = os.listdir(intraday_path)
            latest_files = [f for f in data_files if '_latest.csv' in f]
            
            print(f"Latest data files: {len(latest_files)}")
            
            if latest_files:
                for file in latest_files[:5]:
                    symbol = file.replace('_latest.csv', '')
                    file_path = f"{intraday_path}/{file}"
                    if os.path.exists(file_path):
                        try:
                            df = pd.read_csv(file_path, nrows=1)
                            print(f"  ✅ {symbol}: Data available")
                        except:
                            print(f"  ❌ {symbol}: File error")
                    else:
                        print(f"  ❌ {symbol}: No file")
            else:
                print("No latest data files found")
        else:
            print("Intraday directory not found")
        
        # Check market status
        if scanner.is_market_open():
            print("Market: ✅ OPEN")
        else:
            print("Market: ❌ CLOSED")
            
    elif choice == "5":
        print("\n👋 Exiting...")
        
    else:
        print("\n❌ Invalid choice!")

if __name__ == "__main__":
    main()
