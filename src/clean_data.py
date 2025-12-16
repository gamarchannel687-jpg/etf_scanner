import pandas as pd
import numpy as np

def process_etf_data(df, symbol):
    """Process raw ETF data and calculate all required indicators"""
    
    # Ensure we have required columns
    required_cols = ['Close', 'High', 'Low', 'Volume']
    for col in required_cols:
        if col not in df.columns:
            df[col] = 0
    
    # Calculate technical indicators
    df['SMA_10'] = df['Close'].rolling(window=10).mean()
    df['SMA_20'] = df['Close'].rolling(window=20).mean()
    df['SMA_50'] = df['Close'].rolling(window=50).mean()
    
    # RSI Calculation
    delta = df['Close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    
    # Volume analysis
    df['Volume_SMA'] = df['Volume'].rolling(window=20).mean()
    df['Volume_Ratio'] = df['Volume'] / df['Volume_SMA']
    
    # Trap detection logic
    def detect_traps(row):
        signals = []
        
        # Bull Trap
        if (row['Close'] > row['SMA_50'] and 
            row['RSI'] > 70 and 
            row['Volume_Ratio'] > 2.0):
            signals.append("BULL_TRAP")
        
        # Bear Trap
        if (row['Close'] < row['SMA_50'] and 
            row['RSI'] < 30 and 
            row['Volume_Ratio'] > 2.0):
            signals.append("BEAR_TRAP")
        
        # Volume Trap
        if row['Volume_Ratio'] > 3.0 and abs(row['Close'].pct_change()) < 0.01:
            signals.append("VOLUME_TRAP")
        
        return " | ".join(signals) if signals else "SAFE"
    
    df['trap_alert'] = df.apply(detect_traps, axis=1)
    
    # Calculate signals
    def calculate_signals(row):
        signals = []
        
        # Golden Cross
        if row['SMA_10'] > row['SMA_20'] and row['SMA_10'].shift(1) <= row['SMA_20'].shift(1):
            signals.append("GOLDEN_CROSS")
        
        # Death Cross
        if row['SMA_10'] < row['SMA_20'] and row['SMA_10'].shift(1) >= row['SMA_20'].shift(1):
            signals.append("DEATH_CROSS")
        
        # RSI signals
        if row['RSI'] < 30:
            signals.append("RSI_OVERSOLD")
        elif row['RSI'] > 70:
            signals.append("RSI_OVERBOUGHT")
        
        return " | ".join(signals) if signals else "NEUTRAL"
    
    df['signals'] = df.apply(calculate_signals, axis=1)
    
    return df