import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
import json

class Backtester:
    def __init__(self):
        self.data_path = "C:/Users/pawan/etf_scanner/data/historical"
        self.results_path = "C:/Users/pawan/etf_scanner/backtest_results"
        os.makedirs(self.results_path, exist_ok=True)
    
    def run_backtest(self, symbol, strategy, start_date, end_date):
        """एक ETF और स्ट्रैटेजी का बैकटेस्ट रन करें"""
        print(f"Backtesting {symbol} with {strategy}...")
        
        # हिस्टोरिकल डेटा लोड
        nse_file = f"{self.data_path}/{symbol}_NSE_historical.csv"
        if not os.path.exists(nse_file):
            print(f"No historical data for {symbol}")
            return None
        
        df = pd.read_csv(nse_file, index_col=0, parse_dates=True)
        df = df.loc[start_date:end_date]
        
        if df.empty:
            print(f"No data in date range for {symbol}")
            return None
        
        # स्ट्रैटेजी के अनुसार सिग्नल जनरेट
        signals = self.generate_signals(df, strategy)
        
        if signals.empty:
            print(f"No signals generated for {symbol}")
            return None
        
        # ट्रेड्स कैलकुलेट
        trades = self.calculate_trades(signals, df)
        
        # परफॉर्मेंस मेट्रिक्स
        metrics = self.calculate_metrics(trades)
        
        return {
            'symbol': symbol,
            'strategy': strategy,
            'trades': trades,
            'metrics': metrics,
            'signals': signals
        }
    
    def generate_signals(self, df, strategy):
        """स्ट्रैटेजी के अनुसार सिग्नल जनरेट करें"""
        signals = pd.DataFrame(index=df.index)
        signals['price'] = df['Close']
        
        # सरल मूविंग एवरेज क्रॉसओवर स्ट्रैटेजी
        df['SMA_20'] = df['Close'].rolling(20).mean()
        df['SMA_50'] = df['Close'].rolling(50).mean()
        
        # बाय सिग्नल
        signals['buy_signal'] = (df['SMA_20'] > df['SMA_50']) & (df['SMA_20'].shift(1) <= df['SMA_50'].shift(1))
        
        # सेल सिग्नल
        signals['sell_signal'] = (df['SMA_20'] < df['SMA_50']) & (df['SMA_20'].shift(1) >= df['SMA_50'].shift(1))
        
        return signals
    
    def calculate_trades(self, signals, df):
        """सिग्नल्स से ट्रेड्स कैलकुलेट करें"""
        trades = []
        position = None
        entry_price = 0
        entry_date = None
        
        for date, row in signals.iterrows():
            if position is None and row['buy_signal']:
                # नया बाय ट्रेड
                position = 'LONG'
                entry_price = row['price']
                entry_date = date
                
            elif position == 'LONG' and row['sell_signal']:
                # ट्रेड क्लोज
                exit_price = row['price']
                pct_return = (exit_price - entry_price) / entry_price * 100
                
                trades.append({
                    'entry_date': entry_date,
                    'exit_date': date,
                    'entry_price': entry_price,
                    'exit_price': exit_price,
                    'position': position,
                    'pct_return': pct_return,
                    'result': 'WIN' if pct_return > 0 else 'LOSS'
                })
                
                position = None
        
        return pd.DataFrame(trades) if trades else pd.DataFrame()
    
    def calculate_metrics(self, trades):
        """परफॉर्मेंस मेट्रिक्स कैलकुलेट करें"""
        if trades.empty:
            return {}
        
        metrics = {
            'total_trades': len(trades),
            'winning_trades': len(trades[trades['pct_return'] > 0]),
            'losing_trades': len(trades[trades['pct_return'] <= 0]),
            'win_rate': len(trades[trades['pct_return'] > 0]) / len(trades) * 100,
            'avg_return': trades['pct_return'].mean(),
            'total_return': trades['pct_return'].sum(),
            'max_profit': trades['pct_return'].max(),
            'max_loss': trades['pct_return'].min(),
            'avg_holding_days': (trades['exit_date'] - trades['entry_date']).dt.days.mean()
        }
        
        return metrics
    
    def run_all_backtests(self):
        """सभी ETF और स्ट्रैटेजी का बैकटेस्ट रन करें"""
        print("Starting comprehensive backtesting...")
        
        # ETF लिस्ट
        with open("C:/Users/pawan/etf_scanner/config/etf_list.json", "r") as f:
            etf_list = json.load(f)
        
        all_results = []
        
        # 2 साल पीछे तक डेटा
        end_date = datetime.now()
        start_date = end_date - timedelta(days=730)  # 2 years
        
        for etf in etf_list['nse_etfs'][:5]:  # पहले 5 ETF (स्पीड के लिए)
            # सिंपल स्ट्रैटेजी
            result = self.run_backtest(
                symbol=etf,
                strategy='SMA_Crossover',
                start_date=start_date,
                end_date=end_date
            )
            
            if result:
                all_results.append(result)
                
                # रिजल्ट्स सेव
                result_df = pd.DataFrame([result['metrics']])
                result_df['symbol'] = etf
                result_df['strategy'] = 'SMA_Crossover'
                
                all_results.append(result_df)
        
        # सभी रिजल्ट्स कंबाइन करें
        if all_results:
            final_results = pd.concat(all_results, ignore_index=True)
            
            # सेव करें
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"{self.results_path}/backtest_results_{timestamp}.csv"
            final_results.to_csv(output_file, index=False)
            
            print(f"Backtest results saved to {output_file}")
            
            # सारांश प्रिंट
            self.print_summary(final_results)
            
            return final_results
        else:
            print("No backtest results generated.")
            return None
    
    def print_summary(self, results):
        """बैकटेस्ट सारांश प्रिंट"""
        print("\n" + "="*60)
        print("BACKTEST SUMMARY")
        print("="*60)
        
        if not results.empty:
            print(f"Total ETFs Tested: {len(results)}")
            print(f"Average Win Rate: {results['win_rate'].mean():.1f}%")
            print(f"Average Return per Trade: {results['avg_return'].mean():.2f}%")
            print(f"Best Performer: {results.loc[results['avg_return'].idxmax(), 'symbol']} "
                  f"({results['avg_return'].max():.2f}%)")
            print(f"Worst Performer: {results.loc[results['avg_return'].idxmin(), 'symbol']} "
                  f"({results['avg_return'].min():.2f}%)")

if __name__ == "__main__":
    backtester = Backtester()
    backtester.run_all_backtests()