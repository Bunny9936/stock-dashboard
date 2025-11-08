"""
Stock data fetching module using yfinance.
This module contains functions to fetch and process stock market data.
"""

import yfinance as yf
import pandas as pd
from typing import Optional, Dict, Any
import os


def fetch_stock_data(symbol: str, period: str = "1mo") -> Optional[pd.DataFrame]:
    """
    Fetch historical stock data for a given symbol.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
        period: Time period for data (e.g., '1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
    
    Returns:
        DataFrame containing stock data (Open, High, Low, Close, Volume) or None if error
    """
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period=period)
        return data
    except Exception as e:
        print(f"Error fetching data for {symbol}: {e}")
        return None


def get_stock_info(symbol: str) -> Optional[Dict[str, Any]]:
    """
    Get current stock information and metadata.
    
    Args:
        symbol: Stock ticker symbol
    
    Returns:
        Dictionary containing stock info (name, sector, market cap, etc.) or None if error
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        return info
    except Exception as e:
        print(f"Error fetching info for {symbol}: {e}")
        return None


def get_current_price(symbol: str) -> Optional[float]:
    """
    Get the current stock price for a given symbol.
    
    Args:
        symbol: Stock ticker symbol
    
    Returns:
        Current stock price or None if error
    """
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d")
        if not data.empty:
            return float(data['Close'].iloc[-1])
        return None
    except Exception as e:
        print(f"Error fetching price for {symbol}: {e}")
        return None


def save_stock_data_to_csv(symbol: str, period: str = "1y", data_dir: str = "data") -> bool:
    """
    Fetch stock data and save it to a CSV file.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'INFY.NS')
        period: Time period for data (default: '1y' for 1 year)
        data_dir: Directory to save CSV files (default: 'data')
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Create data directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)
        
        # Fetch stock data
        print(f"Fetching data for {symbol}...")
        data = fetch_stock_data(symbol, period)
        
        if data is None or data.empty:
            print(f"No data available for {symbol}")
            return False
        
        # Calculate daily returns
        # daily_return = (Close - Previous Close) / Previous Close
        data['daily_return'] = data['Close'].pct_change()
        
        # Calculate sentiment_score as 7-day rolling mean of daily returns
        # sentiment_score = daily_return.rolling(7).mean()
        data['sentiment_score'] = data['daily_return'].rolling(window=7, min_periods=1).mean()
        
        # Drop the intermediate daily_return column (optional, keep it if needed)
        # data = data.drop('daily_return', axis=1)
        
        # Create filename from symbol
        filename = f"{symbol}.csv"
        filepath = os.path.join(data_dir, filename)
        
        # Save to CSV
        data.to_csv(filepath)
        print(f"Successfully saved data to {filepath}")
        print(f"  Rows: {len(data)}, Columns: {list(data.columns)}")
        return True
        
    except Exception as e:
        print(f"Error saving data for {symbol}: {e}")
        return False


if __name__ == "__main__":
    """
    Main execution: Download and save CSV files for specified stocks.
    """
    # List of stocks to download
    # Add more Indian stocks (NSE format with .NS suffix)
    stocks = [
        "INFY.NS",      # Infosys
        "TCS.NS",       # Tata Consultancy Services
        "RELIANCE.NS",  # Reliance Industries
        "HDFCBANK.NS",  # HDFC Bank
        "ITC.NS",       # ITC Limited
        "ICICIBANK.NS", # ICICI Bank
        "BHARTIARTL.NS", # Bharti Airtel
        "SBIN.NS",      # State Bank of India
        "BAJFINANCE.NS", # Bajaj Finance
        "HINDUNILVR.NS", # Hindustan Unilever
        "KOTAKBANK.NS", # Kotak Mahindra Bank
        "LT.NS",        # Larsen & Toubro
        "AXISBANK.NS",  # Axis Bank
        "ASIANPAINT.NS", # Asian Paints
        "MARUTI.NS"     # Maruti Suzuki
    ]
    
    print("Starting stock data download...")
    print("=" * 50)
    
    for symbol in stocks:
        save_stock_data_to_csv(symbol, period="1y")
        print("-" * 50)
    
    print("Download complete!")

