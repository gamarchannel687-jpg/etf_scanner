import yfinance as yf
import pandas as pd
import os
import time
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import json
import schedule
import threading

class AutoDataFetcher:
    def __init__(self):
        self.base_path = "C:/Users/pawan/etf_scanner/data"
        self.create_folders()
        self.running = False
        
    def create_folders(self):
        folders = ['nse', 'bse', 'historical', 'today', 'intraday', 'logs', 'backtest']
        for folder in folders:
            path = os.path.join(self.base_path, folder)
            os.makedirs(path, exist_ok=True)
        print("📁 Folders created successfully!")
    
    def get_active_etf_symbols(self):
        """ACTIVE ETFs की लिस्ट - जो अभी trade हो रहे हैं"""
        active_etfs = {
            # NIFTY ETFs
            "NIFTYBEES": {"name": "Nifty 50 ETF", "category": "Index"},
            "BANKBEES": {"name": "Bank Nifty ETF", "category": "Sector"},
            "GOLDBEES": {"name": "Gold ETF", "category": "Commodity"},
            "JUNIORBEES": {"name": "Nifty Next 50 ETF", "category": "Index"},
            "LIQUIDBEES": {"name": "Liquid ETF", "category": "Debt"},
            
            # SECTOR ETFs
            "CONSUMBEES": {"name": "Consumption ETF", "category": "Sector"},
            "ITBEES": {"name": "IT ETF", "category": "Sector"},
            "PHARMABEES": {"name": "Pharma ETF", "category": "Sector"},
            "CPSEETF": {"name": "CPSE ETF", "category": "Sector"},
            "AUTOBEES": {"name": "Auto ETF", "category": "Sector"},
            
            # OTHER POPULAR
            "NETF": {"name": "Nifty 100 ETF", "category": "Index"},
            "SETFNIF50": {"name": "Nifty 50 ETF", "category": "Index"},
            "MON100": {"name": "Motilal Nifty 100", "category": "Index"},
            "MOM100": {"name": "Momentum 100 ETF", "category": "Index"},
            "QNIFTY": {"name": "Quantum Nifty ETF", "category": "Index"},
            
            # BSE ETFs (BSE code के साथ)
            "SILVERBEES": {"name": "Silver ETF", "category": "Commodity"},
            "SGB": {"name": "Sovereign Gold Bond", "category": "Debt"},
        }
        return active_etfs
    
    def verify_etf_active(self, symbol):
        """चेक करें कि ETF active है या नहीं"""
        try:
            ticker = yf.Ticker(f"{symbol}.NS")
            # Quick check - last 2 days data
            data = ticker.history(period="2d")
            return not data.empty
        except:
            return False
    
    def fetch_data_with_retry(self, symbol, years=10, interval="1d"):
        """10 साल का historical data डाउनलोड करें"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                print(f"Attempt {attempt+1} for {symbol} ({years} years)...")
                
                # NSE और BSE दोनों से डेटा
                ticker_nse = yf.Ticker(f"{symbol}.NS")
                ticker_bse = yf.Ticker(f"{symbol}.BO")
                
                # 10 साल का डेटा
                data_nse = ticker_nse.history(period=f"{years}y", interval=interval)
                data_bse = ticker_bse.history(period=f"{years}y", interval=interval)
                
                # Info भी लें
                info_nse = ticker_nse.info
                info_bse = ticker_bse.info
                
                return {
                    "nse": data_nse,
                    "bse": data_bse,
                    "info_nse": info_nse,
                    "info_bse": info_bse,
                    "success": True
                }
                
            except Exception as e:
                print(f"Attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(2)  # Wait before retry
                else:
                    return {
                        "nse": pd.DataFrame(),
                        "bse": pd.DataFrame(),
                        "info_nse": {},
                        "info_bse": {},
                        "success": False,
                        "error": str(e)
                    }
    
    def download_all_historical_data(self, years=10):
        """10 साल का डेटा सभी ETFs के लिए"""
        print(f"\n📊 Downloading {years} years historical data...")
        
        etfs = self.get_active_etf_symbols()
        results = []
        
        for symbol, info in etfs.items():
            print(f"\n📈 Processing {symbol} ({info['name']})...")
            
            # पहले verify करें कि active है
            if not self.verify_etf_active(symbol):
                print(f"⚠️ {symbol} may be delisted or inactive, skipping...")
                results.append({
                    "symbol": symbol,
                    "status": "INACTIVE",
                    "records_nse": 0,
                    "records_bse": 0
                })
                continue
            
            # डेटा डाउनलोड
            data_result = self.fetch_data_with_retry(symbol, years=years)
            
            if data_result["success"] and not data_result["nse"].empty:
                # NSE data save
                nse_file = f"{self.base_path}/historical/{symbol}_NSE_{years}y.csv"
                data_result["nse"].to_csv(nse_file)
                
                # BSE data save (अगर available है)
                if not data_result["bse"].empty:
                    bse_file = f"{self.base_path}/historical/{symbol}_BSE_{years}y.csv"
                    data_result["bse"].to_csv(bse_file)
                
                # Info save
                info_file = f"{self.base_path}/historical/{symbol}_info.json"
                with open(info_file, 'w') as f:
                    json.dump({
                        "nse_info": data_result["info_nse"],
                        "bse_info": data_result["info_bse"],
                        "metadata": {
                            "download_date": datetime.now().strftime("%Y-%m-%d"),
                            "years": years,
                            "records_nse": len(data_result["nse"]),
                            "records_bse": len(data_result["bse"])
                        }
                    }, f, indent=2)
                
                print(f"✅ {symbol}: {len(data_result['nse'])} NSE records, "
                      f"{len(data_result['bse'])} BSE records")
                
                results.append({
                    "symbol": symbol,
                    "status": "SUCCESS",
                    "records_nse": len(data_result["nse"]),
                    "records_bse": len(data_result["bse"]),
                    "start_date": data_result["nse"].index[0].strftime("%Y-%m-%d") if not data_result["nse"].empty else "N/A",
                    "end_date": data_result["nse"].index[-1].strftime("%Y-%m-%d") if not data_result["nse"].empty else "N/A"
                })
                
            else:
                print(f"❌ Failed to download {symbol}")
                results.append({
                    "symbol": symbol,
                    "status": "FAILED",
                    "records_nse": 0,
                    "records_bse": 0
                })
            
            # Delay (API limit से बचने के लिए)
            time.sleep(3)
        
        # Summary report
        self.save_download_summary(results, years)
        return results
    
    def download_intraday_data(self, interval="15m"):
        """Intraday data (market hours में ही)"""
        print(f"\n📥 Downloading intraday data ({interval})...")
        
        if not self.is_market_open():
            print("⏸️ Market is closed. Intraday data not available.")
            return []
        
        etfs = self.get_active_etf_symbols()
        results = []
        
        for symbol in etfs.keys():
            try:
                ticker = yf.Ticker(f"{symbol}.NS")
                # Last 5 days की intraday data
                data = ticker.history(period="5d", interval=interval)
                
                if not data.empty:
                    # Save with timestamp
                    timestamp = datetime.now().strftime('%Y%m%d_%H%M')
                    file_path = f"{self.base_path}/intraday/{symbol}_{interval}_{timestamp}.csv"
                    data.to_csv(file_path)
                    
                    # Latest file
                    latest_path = f"{self.base_path}/intraday/{symbol}_latest.csv"
                    data.to_csv(latest_path)
                    
                    print(f"✅ {symbol}: {len(data)} records")
                    results.append({
                        "symbol": symbol,
                        "records": len(data),
                        "latest_time": data.index[-1].strftime("%H:%M")
                    })
                else:
                    print(f"⚠️ No intraday data for {symbol}")
                    
            except Exception as e:
                print(f"❌ {symbol} intraday error: {e}")
            
            time.sleep(1)  # Rate limiting
        
        return results
    
    def save_download_summary(self, results, years):
        """Download summary save करें"""
        summary_df = pd.DataFrame(results)
        
        # Statistics
        success_count = len(summary_df[summary_df['status'] == 'SUCCESS'])
        total_count = len(summary_df)
        
        print("\n" + "="*60)
        print(f"HISTORICAL DATA DOWNLOAD SUMMARY ({years} YEARS)")
        print("="*60)
        print(f"Total ETFs attempted: {total_count}")
        print(f"Successfully downloaded: {success_count}")
        print(f"Failed/Inactive: {total_count - success_count}")
        
        if success_count > 0:
            avg_records = summary_df[summary_df['status'] == 'SUCCESS']['records_nse'].mean()
            print(f"Average records per ETF: {avg_records:.0f}")
            
            # Earliest and latest dates
            success_df = summary_df[summary_df['status'] == 'SUCCESS']
            if not success_df.empty:
                print(f"Data range: {success_df['start_date'].min()} to {success_df['end_date'].max()}")
        
        # Save summary
        summary_file = f"{self.base_path}/logs/historical_summary_{years}y_{datetime.now().strftime('%Y%m%d')}.csv"
        summary_df.to_csv(summary_file, index=False)
        print(f"Summary saved to: {summary_file}")
    
    from datetime import datetime, time
import pytz

def is_market_open(self):
    """Check if Indian market is open (IST - CORRECTED)"""
    # Get current time in IST
    ist = pytz.timezone('Asia/Kolkata')
    now_ist = datetime.now(ist)
    
    # Market hours: 9:15 to 15:30 IST
    market_open_time = time(9, 15, 0)
    market_close_time = time(15, 30, 0)
    current_time = now_ist.time()
    
    # Weekends
    if now_ist.weekday() >= 5:  # Saturday or Sunday
        return False
    
    # Check if current time is within market hours
    return market_open_time <= current_time <= market_close_time

    def get_market_status(self):
        """Detailed market status"""
        now = datetime.now()
        ist_offset = timedelta(hours=5, minutes=30)
        ist_time = now + ist_offset
        
        status = {
            "current_time_ist": ist_time.strftime("%Y-%m-%d %H:%M:%S"),
            "day_of_week": ist_time.strftime("%A"),
            "is_weekend": ist_time.weekday() >= 5,
            "is_market_open": self.is_market_open()
        }
        
        if status["is_market_open"]:
            market_close = ist_time.replace(hour=15, minute=30, second=0, microsecond=0)
            minutes_remaining = (market_close - ist_time).seconds // 60
            status["minutes_remaining"] = minutes_remaining
            status["market_closes_at"] = "15:30 IST"
        else:
            # Next market open time
            next_open = ist_time.replace(hour=9, minute=15, second=0, microsecond=0)
            if ist_time.hour >= 15 or ist_time.weekday() >= 5:
                # Move to next trading day
                days_to_add = 1
                if ist_time.weekday() == 4:  # Friday
                    days_to_add = 3
                elif ist_time.weekday() == 5:  # Saturday
                    days_to_add = 2
                next_open += timedelta(days=days_to_add)
            
            hours_until_open = (next_open - ist_time).seconds // 3600
            status["next_market_open"] = next_open.strftime("%Y-%m-%d %H:%M")
            status["hours_until_open"] = hours_until_open
        
        return status

def main():
    """Main function with improved options"""
    print("="*60)
    print("ETF DATA FETCHER - ENHANCED VERSION")
    print("="*60)
    
    fetcher = AutoDataFetcher()
    
    # Market status दिखाएं
    status = fetcher.get_market_status()
    print(f"\n📊 MARKET STATUS:")
    print(f"Current Time (IST): {status['current_time_ist']}")
    print(f"Day: {status['day_of_week']}")
    print(f"Market Open: {'✅ YES' if status['is_market_open'] else '❌ NO'}")
    
    if status['is_market_open']:
        print(f"Closes in: {status['minutes_remaining']} minutes")
    else:
        print(f"Next opens: {status.get('next_market_open', 'N/A')}")
    
    print("\n" + "="*60)
    print("SELECT OPTION:")
    print("1. Download 10 YEARS historical data (ALL ETFs)")
    print("2. Download intraday data (15-min intervals)")
    print("3. Download 5 YEARS historical data")
    print("4. Download 2 YEARS historical data (Quick)")
    print("5. Check ETF status and active symbols")
    print("6. Exit")
    
    choice = input("\nEnter choice (1-6): ").strip()
    
    if choice == "1":
        print("\n🔄 This will download 10 YEARS of data for all active ETFs.")
        print("It may take 10-15 minutes. Continue? (y/n): ", end="")
        confirm = input().strip().lower()
        if confirm == 'y':
            fetcher.download_all_historical_data(years=10)
        else:
            print("Cancelled.")
    
    elif choice == "2":
        if status['is_market_open']:
            fetcher.download_intraday_data(interval="15m")
        else:
            print("\n❌ Market is closed. Intraday data only available during market hours.")
            print("Please try during 9:15 AM - 3:30 PM IST, Monday-Friday.")
    
    elif choice == "3":
        fetcher.download_all_historical_data(years=5)
    
    elif choice == "4":
        fetcher.download_all_historical_data(years=2)
    
    elif choice == "5":
        print("\n📋 ACTIVE ETFs LIST:")
        etfs = fetcher.get_active_etf_symbols()
        for i, (symbol, info) in enumerate(etfs.items(), 1):
            active = fetcher.verify_etf_active(symbol)
            status = "✅ ACTIVE" if active else "❌ INACTIVE"
            print(f"{i:2}. {symbol:15} - {info['name']:25} - {info['category']:10} - {status}")
        
        print(f"\nTotal ETFs: {len(etfs)}")
        
        # Verify all
        print("\n🔍 Verifying all ETFs...")
        active_count = 0
        for symbol in etfs.keys():
            if fetcher.verify_etf_active(symbol):
                active_count += 1
                print(f"  ✅ {symbol} - ACTIVE")
            else:
                print(f"  ❌ {symbol} - INACTIVE (may be delisted)")
        
        print(f"\n📊 Summary: {active_count}/{len(etfs)} ETFs are active")
    
    elif choice == "6":
        print("\n👋 Exiting...")
    
    else:
        print("\n❌ Invalid choice!")

if __name__ == "__main__":
    main()