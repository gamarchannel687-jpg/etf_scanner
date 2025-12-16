import pandas as pd
import numpy as np
import json
import os
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings("ignore")
import sys

sys.path.append("C:/Users/pawan/etf_scanner/src")


class ETFAutoScanner:
    def __init__(self):
        self.data_path = "C:/Users/pawan/etf_scanner/data"
        self.results = []

    def load_historical_data(self, symbol, years=10):
        """10 साल का historical data लोड करें"""
        hist_file = f"{self.data_path}/historical/{symbol}_NSE_{years}y.csv"

        if os.path.exists(hist_file):
            try:
                df = pd.read_csv(hist_file, index_col=0, parse_dates=True)
                print(f"Loaded {symbol}: {len(df)} records")
                return df
            except Exception as e:
                print(f"Error loading {symbol}: {e}")

        return None

    def calculate_technical_indicators(self, df):
        """Technical indicators calculate करें"""
        if df is None or len(df) < 50:
            return None

        df = df.copy()

        # Moving Averages
        df["SMA_20"] = df["Close"].rolling(window=20).mean()
        df["SMA_50"] = df["Close"].rolling(window=50).mean()
        df["SMA_200"] = df["Close"].rolling(window=200).mean()

        # RSI
        delta = df["Close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df["RSI"] = 100 - (100 / (1 + rs))

        # Support & Resistance
        df["Support"] = df["Low"].rolling(20).min()
        df["Resistance"] = df["High"].rolling(20).max()

        return df

    def detect_signals(self, df, symbol):
        """Signal detection"""
        if df is None or len(df) < 10:
            return []

        latest = df.iloc[-1]
        signals = []

        # STRATEGY 1: RSI OVERSOLD
        if latest["RSI"] < 35:
            entry_price = latest["Close"]
            signals.append(
                {
                    "strategy": "RSI_OVERSOLD",
                    "action": "BUY",
                    "entry_price": entry_price,
                    "stop_loss": entry_price * 0.97,
                    "target": entry_price * 1.05,
                    "confidence": 70,
                    "reasons": [f"RSI oversold: {latest['RSI']:.1f}"],
                }
            )

        # STRATEGY 2: SUPPORT BOUNCE
        if (
            latest["Close"] > latest["Support"]
            and abs(latest["Close"] - latest["Support"]) / latest["Support"] < 0.02
        ):
            entry_price = latest["Close"]
            signals.append(
                {
                    "strategy": "SUPPORT_BOUNCE",
                    "action": "BUY",
                    "entry_price": entry_price,
                    "stop_loss": latest["Support"] * 0.98,
                    "target": latest["Resistance"],
                    "confidence": 65,
                    "reasons": [f"Near support: Rs{latest['Support']:.2f}"],
                }
            )

        # STRATEGY 3: TREND FOLLOWING
        if latest["Close"] > latest["SMA_20"] and latest["SMA_20"] > latest["SMA_50"]:
            entry_price = latest["Close"]
            signals.append(
                {
                    "strategy": "TREND_FOLLOWING",
                    "action": "BUY",
                    "entry_price": entry_price,
                    "stop_loss": entry_price * 0.95,
                    "target": entry_price * 1.10,
                    "confidence": 75,
                    "reasons": ["Uptrend: Price > SMA20 > SMA50"],
                }
            )

        return signals

    def run_backtest(self, symbol, strategy, historical_df, test_years=2):
        """Backtesting"""
        if historical_df is None or len(historical_df) < 100:
            return None

        print(f"  Backtesting {strategy} for {symbol}")

        # Test period
        end_date = historical_df.index[-1]
        start_date = end_date - timedelta(days=test_years * 365)
        test_df = historical_df[historical_df.index >= start_date].copy()

        if len(test_df) < 50:
            return None

        test_df = self.calculate_technical_indicators(test_df)
        if test_df is None:
            return None

        # Simple backtest
        trades = []
        for i in range(20, len(test_df) - 1):
            current = test_df.iloc[i]

            # Buy condition based on strategy
            buy_condition = False

            if strategy == "RSI_OVERSOLD":
                buy_condition = current["RSI"] < 35
            elif strategy == "SUPPORT_BOUNCE":
                buy_condition = (
                    abs(current["Close"] - current["Support"]) / current["Support"]
                    < 0.02
                )
            elif strategy == "TREND_FOLLOWING":
                buy_condition = (
                    current["Close"] > current["SMA_20"]
                    and current["SMA_20"] > current["SMA_50"]
                )

            if buy_condition:
                entry_price = current["Close"]
                exit_price = test_df.iloc[i + 1]["Close"]
                return_pct = (exit_price - entry_price) / entry_price * 100

                trades.append(
                    {
                        "return": return_pct,
                        "entry_date": test_df.index[i],
                        "exit_date": test_df.index[i + 1],
                    }
                )

        # Calculate metrics
        if trades:
            returns = [t["return"] for t in trades]
            win_rate = sum(1 for r in returns if r > 0) / len(returns) * 100
            avg_return = np.mean(returns)

            return {
                "win_rate": win_rate,
                "avg_return": avg_return,
                "total_trades": len(trades),
                "max_gain": max(returns) if returns else 0,
                "max_loss": min(returns) if returns else 0,
            }

        return None

    def scan_etf(self, symbol):
        """एक ETF scan करें"""
        print(f"\nScanning {symbol}...")

        hist_data = self.load_historical_data(symbol, years=10)
        if hist_data is None:
            print(f"  No data for {symbol}")
            return []

        df_with_indicators = self.calculate_technical_indicators(hist_data)
        if df_with_indicators is None:
            return []

        signals = self.detect_signals(df_with_indicators, symbol)

        final_signals = []
        for signal in signals:
            backtest = self.run_backtest(symbol, signal["strategy"], hist_data)

            if backtest:
                signal["backtest"] = backtest
                if backtest["win_rate"] > 60:
                    signal["confidence"] = min(95, signal["confidence"] + 10)

            final_signals.append(signal)

        return final_signals

    def run_complete_scan(self):
        """Complete scan"""
        print("\n" + "=" * 60)
        print("ETF SCANNER - COMPLETE ANALYSIS")
        print("=" * 60)
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

        from data_fetcher import AutoDataFetcher

        fetcher = AutoDataFetcher()
        etfs = fetcher.get_active_etf_symbols()

        all_results = []

        for symbol in etfs.keys():
            signals = self.scan_etf(symbol)

            for signal in signals:
                result = {
                    "scan_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "symbol": symbol,
                    "action": signal["action"],
                    "strategy": signal["strategy"],
                    "entry_price": signal["entry_price"],
                    "stop_loss": signal["stop_loss"],
                    "target": signal["target"],
                    "confidence": signal["confidence"],
                    "reasons": " | ".join(signal["reasons"]),
                }

                if "backtest" in signal:
                    bt = signal["backtest"]
                    result["backtest_win_rate"] = bt["win_rate"]
                    result["backtest_avg_return"] = bt["avg_return"]

                all_results.append(result)

                print(
                    f"  {symbol:15} | {signal['action']:4} | "
                    f"Entry: Rs{signal['entry_price']:7.2f} | "
                    f"Target: Rs{signal['target']:7.2f} | "
                    f"Conf: {signal['confidence']:.0f}%"
                )

        if all_results:
            df_results = pd.DataFrame(all_results)
            df_results = df_results.sort_values("confidence", ascending=False)

            today_str = datetime.now().strftime("%Y%m%d_%H%M")
            result_file = f"{self.data_path}/today/scan_results_{today_str}.csv"
            df_results.to_csv(result_file, index=False)

            latest_file = f"{self.data_path}/today/latest_scan.csv"
            df_results.to_csv(latest_file, index=False)

            print("\n" + "=" * 60)
            print("SCAN COMPLETE")
            print("=" * 60)
            print(f"Total signals: {len(df_results)}")
            print(f"Buy signals: {len(df_results[df_results['action'] == 'BUY'])}")
            print(f"Results saved to: {result_file}")

            return df_results
        else:
            print("\nNo signals found.")
            return pd.DataFrame()


def main():
    """Main function"""
    scanner = ETFAutoScanner()

    print("\nETF AUTO-SCANNER")
    print("=" * 60)

    while True:
        print("\nOPTIONS:")
        print("1. Run complete scan")
        print("2. View latest results")
        print("3. Exit")

        choice = input("\nEnter choice (1-3): ").strip()

        if choice == "1":
            scanner.run_complete_scan()

        elif choice == "2":
            latest_file = "C:/Users/pawan/etf_scanner/data/today/latest_scan.csv"
            if os.path.exists(latest_file):
                df = pd.read_csv(latest_file)
                if not df.empty:
                    print(f"\nLATEST RESULTS ({len(df)} signals)")
                    print("=" * 60)
                    print(df.to_string(index=False))
                else:
                    print("\nNo results found.")
            else:
                print("\nNo scan results yet.")

        elif choice == "3":
            print("\nExiting...")
            break

        else:
            print("\nInvalid choice!")


if __name__ == "__main__":
    main()
