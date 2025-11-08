"""
Main FastAPI application entry point.
This file sets up the FastAPI server and defines API endpoints for the stock dashboard.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn
import pandas as pd
import os
from datetime import timedelta
import yfinance as yf

# Initialize FastAPI app
app = FastAPI(title="Stock Dashboard API", version="1.0.0")

# Add CORS middleware to allow frontend (index.html) to make API requests
# This enables cross-origin requests from the browser
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory to serve the HTML dashboard
app.mount("/static", StaticFiles(directory="static"), name="static")

# Data directory path
DATA_DIR = "data"


# Pydantic models for structured API responses
class StockDataPoint(BaseModel):
    """Model for a single data point in stock history."""
    date: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    sentiment_score: Optional[float] = None


class StockDataResponse(BaseModel):
    """Response model for stock data endpoint."""
    symbol: str
    data: List[StockDataPoint]


class StockSummary(BaseModel):
    """Response model for stock summary endpoint."""
    symbol: str
    week_52_high: float
    week_52_low: float
    average_close: float
    current_price: Optional[float] = None


class ComparisonData(BaseModel):
    """Model for normalized comparison data of a single stock."""
    symbol: str
    dates: List[str]
    normalized_prices: List[float]
    original_prices: List[float]


class ComparisonResponse(BaseModel):
    """Response model for stock comparison endpoint."""
    symbol1: str
    symbol2: str
    data1: ComparisonData
    data2: ComparisonData


def get_available_symbols() -> List[str]:
    """
    Read all CSV filenames from the data/ directory and extract company symbols.
    Returns a list of symbols (without .csv extension).
    """
    if not os.path.exists(DATA_DIR):
        return []
    
    symbols = []
    for filename in os.listdir(DATA_DIR):
        if filename.endswith('.csv'):
            # Remove .csv extension to get the symbol
            symbol = filename[:-4]
            symbols.append(symbol)
    
    return sorted(symbols)


def load_stock_csv(symbol: str) -> Optional[pd.DataFrame]:
    """
    Load stock data from CSV file in the data/ directory.
    Returns DataFrame with Date as index, or None if file not found.
    """
    filepath = os.path.join(DATA_DIR, f"{symbol}.csv")
    
    if not os.path.exists(filepath):
        return None
    
    try:
        # Read CSV and parse Date column as datetime index
        df = pd.read_csv(filepath, index_col=0, parse_dates=True)
        return df
    except Exception as e:
        print(f"Error loading CSV for {symbol}: {e}")
        return None


@app.get("/")
async def read_root():
    """
    Root endpoint that serves the main dashboard HTML page.
    """
    return FileResponse("static/index.html")


@app.get("/favicon.ico")
async def favicon():
    """
    Favicon endpoint to prevent 404 errors.
    Returns a 204 No Content response to suppress browser favicon requests.
    """
    return Response(status_code=204)


@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify the API is running.
    """
    return {"status": "healthy", "message": "Stock Dashboard API is running"}


@app.get("/companies", response_model=List[str])
async def get_companies():
    """
    List all available company symbols by reading CSV filenames from the data/ directory.
    Returns a list of stock symbols (e.g., ["INFY.NS", "TCS.NS"]).
    """
    symbols = get_available_symbols()
    return symbols


@app.get("/data/{symbol}", response_model=StockDataResponse)
async def get_data(symbol: str):
    """
    Return the last 30 days of stock data for the given symbol as JSON.
    First tries to read from CSV files in the data/ directory.
    If not found, fetches live data from yfinance dynamically.
    
    Args:
        symbol: Stock ticker symbol (e.g., "INFY.NS", "AAPL", "MSFT")
    
    Returns:
        StockDataResponse with last 30 days of data
    
    Raises:
        HTTPException 404 if symbol not found
    """
    # First try to load from CSV
    df = load_stock_csv(symbol)
    
    # If not found in CSV, fetch live data from yfinance
    if df is None or df.empty:
        try:
            print(f"CSV not found for {symbol}, fetching live data from yfinance...")
            ticker = yf.Ticker(symbol)
            df = ticker.history(period="1mo")  # Fetch 1 month of data
            
            if df is None or df.empty:
                raise HTTPException(
                    status_code=404,
                    detail=f"Symbol '{symbol}' not found. Please check the symbol and try again."
                )
            
            # Calculate sentiment_score for live data
            df['daily_return'] = df['Close'].pct_change()
            df['sentiment_score'] = df['daily_return'].rolling(window=7, min_periods=1).mean()
            
        except HTTPException:
            # Re-raise HTTPException as-is
            raise
        except Exception as e:
            # For other exceptions, wrap in HTTPException
            raise HTTPException(
                status_code=404,
                detail=f"Error fetching data for '{symbol}': {str(e)}"
            )
    
    # Filter last 30 days
    # Get the most recent date and calculate 30 days back
    if df.index.max() is pd.NaT:
        raise HTTPException(status_code=500, detail="Invalid date index in data")
    
    end_date = df.index.max()
    start_date = end_date - timedelta(days=30)
    
    # Filter data for last 30 days
    recent_data = df[df.index >= start_date].tail(30)
    
    if recent_data.empty:
        raise HTTPException(status_code=404, detail=f"No data available for the last 30 days for {symbol}")
    
    # Convert to list of data points
    # Filter out any rows with NaN values to avoid conversion errors
    recent_data_clean = recent_data.dropna(subset=['Open', 'High', 'Low', 'Close', 'Volume'])
    
    if recent_data_clean.empty:
        raise HTTPException(status_code=404, detail=f"No valid data available for the last 30 days for {symbol}")
    
    data_points = []
    for date, row in recent_data_clean.iterrows():
        # Get sentiment_score if it exists, otherwise None
        sentiment_score = None
        if 'sentiment_score' in row and pd.notna(row['sentiment_score']):
            sentiment_score = float(row['sentiment_score'])
        
        data_points.append(StockDataPoint(
            date=date.strftime("%Y-%m-%d"),
            open=float(row['Open']),
            high=float(row['High']),
            low=float(row['Low']),
            close=float(row['Close']),
            volume=int(row['Volume']),
            sentiment_score=sentiment_score
        ))
    
    return StockDataResponse(symbol=symbol, data=data_points)


@app.get("/summary/{symbol}", response_model=StockSummary)
async def get_summary(symbol: str):
    """
    Return 52-week high, low, and average close price for the given symbol.
    Calculates statistics from the last 52 weeks (approximately 1 year) of data.
    First tries to read from CSV files, if not found fetches live data from yfinance.
    
    Args:
        symbol: Stock ticker symbol
    
    Returns:
        StockSummary with 52-week statistics
    
    Raises:
        HTTPException 404 if symbol not found
    """
    # First try to load from CSV
    df = load_stock_csv(symbol)
    
    # If not found in CSV, fetch live data from yfinance
    if df is None or df.empty:
        try:
            print(f"CSV not found for {symbol}, fetching live data from yfinance...")
            ticker = yf.Ticker(symbol)
            df = ticker.history(period="1y")  # Fetch 1 year of data
            
            if df is None or df.empty:
                raise HTTPException(
                    status_code=404,
                    detail=f"Symbol '{symbol}' not found. Please check the symbol and try again."
                )
        except HTTPException:
            # Re-raise HTTPException as-is
            raise
        except Exception as e:
            # For other exceptions, wrap in HTTPException
            raise HTTPException(
                status_code=404,
                detail=f"Error fetching data for '{symbol}': {str(e)}"
            )
    
    # Get last 52 weeks of data (approximately 1 year = 252 trading days)
    # Use last 252 rows or all available data if less
    weeks_52_data = df.tail(252) if len(df) >= 252 else df
    
    if weeks_52_data.empty:
        raise HTTPException(status_code=404, detail=f"No data available for {symbol}")
    
    # Calculate statistics
    week_52_high = float(weeks_52_data['High'].max())
    week_52_low = float(weeks_52_data['Low'].min())
    average_close = float(weeks_52_data['Close'].mean())
    
    # Get current price (most recent close)
    current_price = float(df['Close'].iloc[-1]) if not df.empty else None
    
    return StockSummary(
        symbol=symbol,
        week_52_high=week_52_high,
        week_52_low=week_52_low,
        average_close=average_close,
        current_price=current_price
    )


@app.get("/compare", response_model=ComparisonResponse)
async def compare_stocks(
    symbol1: str = Query(..., description="First stock symbol to compare"),
    symbol2: str = Query(..., description="Second stock symbol to compare")
):
    """
    Compare normalized performance of two stocks.
    Normalizes both stocks to start at 100 to enable fair comparison regardless of absolute price.
    
    Args:
        symbol1: First stock symbol (e.g., "INFY.NS")
        symbol2: Second stock symbol (e.g., "TCS.NS")
    
    Returns:
        ComparisonResponse with normalized price data for both stocks
    
    Raises:
        HTTPException 404 if either symbol not found
    """
    # Load data for both symbols
    df1 = load_stock_csv(symbol1)
    df2 = load_stock_csv(symbol2)
    
    # Check if symbols exist
    if df1 is None or df1.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Symbol '{symbol1}' not found. Available symbols: {', '.join(get_available_symbols())}"
        )
    
    if df2 is None or df2.empty:
        raise HTTPException(
            status_code=404,
            detail=f"Symbol '{symbol2}' not found. Available symbols: {', '.join(get_available_symbols())}"
        )
    
    # Get the overlapping date range for fair comparison
    common_start = max(df1.index.min(), df2.index.min())
    common_end = min(df1.index.max(), df2.index.max())
    
    # Filter both dataframes to common date range
    df1_filtered = df1[(df1.index >= common_start) & (df1.index <= common_end)]
    df2_filtered = df2[(df2.index >= common_start) & (df2.index <= common_end)]
    
    if df1_filtered.empty or df2_filtered.empty:
        raise HTTPException(
            status_code=400,
            detail="No overlapping date range found between the two stocks"
        )
    
    # Align dataframes by date index to ensure matching dates
    # This ensures both stocks have data for the same dates
    df1_aligned = df1_filtered.reindex(df1_filtered.index.intersection(df2_filtered.index))
    df2_aligned = df2_filtered.reindex(df1_filtered.index.intersection(df2_filtered.index))
    
    # Remove any rows where either stock has NaN values (missing data)
    valid_mask = df1_aligned['Close'].notna() & df2_aligned['Close'].notna()
    df1_aligned = df1_aligned[valid_mask]
    df2_aligned = df2_aligned[valid_mask]
    
    if df1_aligned.empty or df2_aligned.empty:
        raise HTTPException(
            status_code=400,
            detail="No matching dates with valid data found between the two stocks"
        )
    
    # Normalize prices: set first price to 100, scale others proportionally
    # This allows comparing percentage changes regardless of absolute price levels
    def normalize_prices(prices: pd.Series) -> List[float]:
        if len(prices) == 0:
            return []
        first_price = prices.iloc[0]
        if first_price == 0:
            return [0.0] * len(prices)
        normalized = (prices / first_price) * 100
        return normalized.tolist()
    
    # Get close prices (now aligned by date)
    prices1 = df1_aligned['Close']
    prices2 = df2_aligned['Close']
    
    # Normalize both
    normalized1 = normalize_prices(prices1)
    normalized2 = normalize_prices(prices2)
    
    # Get dates as strings (both should have the same dates now)
    dates = [date.strftime("%Y-%m-%d") for date in df1_aligned.index]
    
    return ComparisonResponse(
        symbol1=symbol1,
        symbol2=symbol2,
        data1=ComparisonData(
            symbol=symbol1,
            dates=dates,
            normalized_prices=normalized1,
            original_prices=prices1.tolist()
        ),
        data2=ComparisonData(
            symbol=symbol2,
            dates=dates,
            normalized_prices=normalized2,
            original_prices=prices2.tolist()
        )
    )


# Legacy endpoints for backward compatibility with existing frontend
# These endpoints use yfinance to fetch live data (not from CSV files)
@app.get("/api/stocks/{symbol}")
async def get_stock(symbol: str):
    """
    Legacy endpoint: Get stock information and current price for a given symbol.
    Uses yfinance to fetch live data (not from CSV files).
    This endpoint is kept for backward compatibility with the existing frontend.
    
    Data validation applied:
    - Validates price data exists and is positive
    - Handles missing info fields gracefully
    """
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        data = ticker.history(period="1d")
        
        if info is None:
            raise HTTPException(status_code=404, detail=f"Stock symbol {symbol} not found")
        
        # Clean and validate price data
        if data.empty:
            current_price = None
        else:
            # Get the most recent valid close price
            data_clean = data.dropna(subset=['Close'])
            if data_clean.empty or data_clean['Close'].iloc[-1] <= 0:
                current_price = None
            else:
                current_price = float(data_clean['Close'].iloc[-1])
        
        # Helper function to safely get numeric values from info
        def safe_get_numeric(key, default="N/A"):
            value = info.get(key)
            if value is None:
                return default
            try:
                num_value = float(value)
                return num_value if num_value > 0 else default
            except (ValueError, TypeError):
                return default
        
        return {
            "symbol": symbol,
            "name": info.get("longName", info.get("shortName", "N/A")),
            "currentPrice": current_price,
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "marketCap": safe_get_numeric("marketCap", "N/A"),
            "volume": safe_get_numeric("volume", "N/A"),
            "previousClose": safe_get_numeric("previousClose", "N/A"),
            "dayHigh": safe_get_numeric("dayHigh", "N/A"),
            "dayLow": safe_get_numeric("dayLow", "N/A"),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stocks/{symbol}/history")
async def get_stock_history(symbol: str, period: str = "1mo"):
    """
    Legacy endpoint: Get historical stock data for a given symbol.
    Uses yfinance to fetch live data (not from CSV files).
    Period options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    This endpoint is kept for backward compatibility with the existing frontend.
    
    Data cleaning applied:
    - Removes rows with NaN values in critical columns
    - Filters out invalid data (negative prices, invalid price relationships)
    - Ensures data type consistency
    """
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period=period)
        
        if data is None or data.empty:
            raise HTTPException(status_code=404, detail=f"No data found for symbol {symbol}")
        
        # Data cleaning and validation
        # 1. Remove rows with NaN values in critical columns
        data_clean = data.dropna(subset=['Open', 'High', 'Low', 'Close', 'Volume'])
        
        if data_clean.empty:
            raise HTTPException(status_code=404, detail=f"No valid data found for symbol {symbol} after cleaning")
        
        # 2. Filter out invalid data (negative prices, zero prices, invalid relationships)
        # Valid stock data should have: Low <= Open/Close/High <= High, and all prices > 0
        valid_mask = (
            (data_clean['Open'] > 0) &
            (data_clean['High'] > 0) &
            (data_clean['Low'] > 0) &
            (data_clean['Close'] > 0) &
            (data_clean['Volume'] >= 0) &  # Volume can be 0 on some days
            (data_clean['Low'] <= data_clean['Open']) &
            (data_clean['Low'] <= data_clean['Close']) &
            (data_clean['Low'] <= data_clean['High']) &
            (data_clean['High'] >= data_clean['Open']) &
            (data_clean['High'] >= data_clean['Close'])
        )
        
        data_clean = data_clean[valid_mask]
        
        if data_clean.empty:
            raise HTTPException(status_code=404, detail=f"No valid data found for symbol {symbol} after validation")
        
        # 3. Ensure data type consistency and convert to JSON format
        data_dict = {
            "dates": data_clean.index.strftime("%Y-%m-%d").tolist(),
            "open": [float(x) for x in data_clean["Open"].tolist()],
            "high": [float(x) for x in data_clean["High"].tolist()],
            "low": [float(x) for x in data_clean["Low"].tolist()],
            "close": [float(x) for x in data_clean["Close"].tolist()],
            "volume": [int(x) for x in data_clean["Volume"].tolist()],
        }
        
        return data_dict
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    """
    Run the FastAPI server using uvicorn.
    """
    uvicorn.run(app, host="127.0.0.1", port=8001)
