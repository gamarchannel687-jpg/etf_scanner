import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

class QuickETFScanner:
    def __init__(self):
        self.data_path = "C:/Users/pawan/etf_scanner/data"
        os.makedirs(self.data_path, exist_ok=True)
    
    def get_etf_list(self):
        """Popular ETFs"""
        return [
            "NIFTYBEES",  # Nifty 50
            "BANKBEES",   # Bank Nifty
            "GOLDBEES",   # Gold
            "JUNIORBEES", # Nifty Next 50
            "ITBEES",     # IT Sector
            "CPSEETF",    # CPSE
            "LIQUIDBEES", # Liquid
        ]
    
    def download_latest_data(self, symbol):
        """Latest data download"""
        try:
            ticker = yf.Ticker(f"{symbol}.NS")
            data = ticker.history(period="1mo")
            
            if not data.empty:
                # Save
                file_path = f"{self.data_path}/{symbol}_latest.csv"
                data.to_csv(file_path)
                return data
        except:
            pass
        return None
    
    def calculate_signals(self, df):
        """Simple signal calculation"""
        if df is None or len(df) < 20:
            return []
        
        latest = df.iloc[-1]
        
        signals = []
        
        # Simple moving average crossover
        df['SMA_10'] = df['Close'].rolling(10).mean()
        df['SMA_20'] = df['Close'].rolling(20).mean()
        
        if 'SMA_10' in df.columns and 'SMA_20' in df.columns:
    if latest['SMA_10'] > latest['SMA_20'] and df['SMA_10'].iloc[-2] <= df['SMA_20'].iloc[-2]:
            signals.append({
                'type': 'BUY',
                'reason': 'SMA 10 crossed above SMA 20',
                'price': latest['Close'],
                'target': latest['Close'] * 1.05,
                'stop_loss': latest['Close'] * 0.97
            })
        
        # RSI calculation
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        if rsi.iloc[-1] < 30:
            signals.append({
                'type': 'BUY',
                'reason': f'RSI oversold: {rsi.iloc[-1]:.1f}',
                'price': latest['Close'],
                'target': latest['Close'] * 1.08,
                'stop_loss': latest['Close'] * 0.95
            })
        
        return signals
    
    def scan_all(self):
        """Scan all ETFs"""
        print("\n" + "="*60)
        print("QUICK ETF SCANNER")
        print("="*60)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print()
        
        etfs = self.get_etf_list()
        all_signals = []
        
        for symbol in etfs:
            print(f"Scanning {symbol}...", end=' ')
            
            data = self.download_latest_data(symbol)
            signals = self.calculate_signals(data)
            
            if signals:
                print(f"✅ {len(signals)} signal(s)")
                for signal in signals:
                    all_signals.append({
                        'symbol': symbol,
                        'type': signal['type'],
                        'price': signal['price'],
                        'target': signal['target'],
                        'stop_loss': signal['stop_loss'],
                        'reason': signal['reason'],
                        'time': datetime.now().strftime("%H:%M:%S")
                    })
            else:
                print("⏸️ No signal")
        
        # Display results
        if all_signals:
            print("\n" + "="*60)
            print("SCAN RESULTS")
            print("="*60)
            
            for signal in all_signals:
                gain_pct = ((signal['target'] / signal['price']) - 1) * 100
                print(f"{signal['symbol']:12} | {signal['type']:4} | "
                      f"Price: Rs{signal['price']:7.2f} | "
                      f"Target: Rs{signal['target']:7.2f} (+{gain_pct:.1f}%) | "
                      f"Reason: {signal['reason']}")
            
            # Save results
            df = pd.DataFrame(all_signals)
            results_file = f"{self.data_path}/quick_scan_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
            df.to_csv(results_file, index=False)
            print(f"\nResults saved to: {results_file}")
        else:
            print("\nNo signals found today.")
        
        return all_signals

def main():
    scanner = QuickETFScanner()
    scanner.scan_all()
    
    print("\n" + "="*60)
    print("Options:")
    print("1. Scan again")
    print("2. Exit")
    
    choice = input("\nEnter choice (1-2): ")
    if choice == "1":
        main()

if __name__ == "__main__":
    main()