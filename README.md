# Stock Dashboard

A comprehensive stock data dashboard built with Python, FastAPI, Pandas, and yfinance. This application provides real-time stock data visualization, sentiment analysis, and interactive charts.

## 📋 Project Overview

This stock dashboard application allows users to:
- View stock data from CSV files (local data) or live data from yfinance
- Visualize stock prices with interactive charts using Chart.js
- Analyze stock performance with 7-day moving averages
- Calculate volatility scores and sentiment scores
- Compare multiple stocks
- View 52-week high/low statistics

### Key Features

- **Interactive Dashboard**: Modern web interface with Chart.js visualizations
- **Data Sources**: Supports both CSV files and live yfinance data
- **Sentiment Analysis**: Calculates sentiment scores using 7-day rolling mean of daily returns
- **Volatility Metrics**: Computes volatility scores from historical data
- **Stock Comparison**: Compare normalized performance of multiple stocks
- **RESTful API**: Clean FastAPI backend with comprehensive endpoints

## 🚀 Setup Steps

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd stock_dashboard
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

   This will install all required packages including:
   - FastAPI
   - uvicorn
   - pandas
   - numpy
   - yfinance
   - matplotlib
   - plotly
   - And their dependencies

3. **Download stock data (optional but recommended):**
   ```bash
   python data_fetch.py
   ```
   
   This will download stock data for INFY.NS and TCS.NS and save them as CSV files in the `data/` directory with sentiment scores calculated.

## 🏃 Commands to Run

### 1. Download Stock Data

To fetch and save stock data to CSV files:

```bash
python data_fetch.py
```

**What it does:**
- Fetches 1 year of historical data for INFY.NS and TCS.NS
- Calculates daily returns and sentiment scores
- Saves data to `data/INFY.NS.csv` and `data/TCS.NS.csv`

**Output:**
```
Starting stock data download...
==================================================
Fetching data for INFY.NS...
Successfully saved data to data\INFY.NS.csv
  Rows: 249, Columns: ['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits', 'daily_return', 'sentiment_score']
--------------------------------------------------
Fetching data for TCS.NS...
Successfully saved data to data\TCS.NS.csv
  Rows: 249, Columns: ['Open', 'High', 'Low', 'Close', 'Volume', 'Dividends', 'Stock Splits', 'daily_return', 'sentiment_score']
--------------------------------------------------
Download complete!
```

### 2. Start the FastAPI Server

To run the application:

```bash
uvicorn main:app --reload
```

**What it does:**
- Starts the FastAPI server on `http://localhost:8000`
- Enables auto-reload (server restarts automatically on code changes)
- Serves the dashboard at the root URL

**Output:**
```
INFO:     Will watch for changes in these directories: ['C:\\Users\\...\\stock_dashboard']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [...]
INFO:     Started server process [...]
INFO:     Application startup complete.
```

**Access the application:**
- Dashboard: http://localhost:8000
- API Documentation: http://localhost:8000/docs
- Alternative API Docs: http://localhost:8000/redoc

## 📡 Example API Endpoints

### CSV-Based Endpoints (Read from local CSV files)

#### 1. Get List of Available Companies
```bash
GET /companies
```

**Response:**
```json
["INFY.NS", "TCS.NS"]
```

**Example:**
```bash
curl http://localhost:8000/companies
```

#### 2. Get Stock Data (Last 30 Days)
```bash
GET /data/{symbol}
```

**Example:**
```bash
curl http://localhost:8000/data/INFY.NS
```

**Response:**
```json
{
  "symbol": "INFY.NS",
  "data": [
    {
      "date": "2025-10-08",
      "open": 1435.03,
      "high": 1475.41,
      "low": 1433.06,
      "close": 1472.46,
      "volume": 4657192,
      "sentiment_score": 0.00456
    },
    ...
  ]
}
```

#### 3. Get 52-Week Summary
```bash
GET /summary/{symbol}
```

**Example:**
```bash
curl http://localhost:8000/summary/TCS.NS
```

**Response:**
```json
{
  "symbol": "TCS.NS",
  "week_52_high": 1948.78,
  "week_52_low": 1269.43,
  "average_close": 1600.50,
  "current_price": 1476.80
}
```

#### 4. Compare Two Stocks
```bash
GET /compare?symbol1=INFY.NS&symbol2=TCS.NS
```

**Example:**
```bash
curl "http://localhost:8000/compare?symbol1=INFY.NS&symbol2=TCS.NS"
```

**Response:**
```json
{
  "symbol1": "INFY.NS",
  "symbol2": "TCS.NS",
  "data1": {
    "symbol": "INFY.NS",
    "dates": ["2025-10-08", ...],
    "normalized_prices": [100.0, 101.2, ...],
    "original_prices": [1472.46, 1486.54, ...]
  },
  "data2": {
    "symbol": "TCS.NS",
    "dates": ["2025-10-08", ...],
    "normalized_prices": [100.0, 99.8, ...],
    "original_prices": [3850.20, 3842.10, ...]
  }
}
```

### Live Data Endpoints (Fetch from yfinance)

#### 5. Get Stock Information
```bash
GET /api/stocks/{symbol}
```

**Example:**
```bash
curl http://localhost:8000/api/stocks/AAPL
```

**Response:**
```json
{
  "symbol": "AAPL",
  "name": "Apple Inc.",
  "currentPrice": 268.47,
  "sector": "Technology",
  "industry": "Consumer Electronics",
  "marketCap": 3967007326208.0,
  "volume": 45234567,
  "previousClose": 269.77,
  "dayHigh": 272.29,
  "dayLow": 266.78
}
```

#### 6. Get Historical Data
```bash
GET /api/stocks/{symbol}/history?period=1mo
```

**Example:**
```bash
curl "http://localhost:8000/api/stocks/MSFT/history?period=1mo"
```

**Response:**
```json
{
  "dates": ["2025-10-08", "2025-10-09", ...],
  "open": [258.06, 254.04, ...],
  "high": [260.12, 256.89, ...],
  "low": [257.45, 253.21, ...],
  "close": [259.23, 255.67, ...],
  "volume": [23456789, 19876543, ...]
}
```

**Period Options:** `1d`, `5d`, `1mo`, `3mo`, `6mo`, `1y`, `2y`, `5y`, `10y`, `ytd`, `max`

## 🖥️ Dashboard Usage

### Accessing the Dashboard

1. **Start the server** (if not already running):
   ```bash
   uvicorn main:app --reload
   ```

2. **Open your web browser** and navigate to:
   ```
   http://localhost:8000
   ```

### Using the Dashboard

1. **View Available Companies**
   - The dashboard automatically loads available companies from the `/companies` endpoint
   - Companies are displayed as clickable buttons

2. **Select a Company**
   - Click on any company button (e.g., "INFY.NS" or "TCS.NS")
   - The dashboard will fetch data and display:
     - **Stock Price Chart**: Interactive Chart.js visualization showing:
       - Closing prices (blue line with fill)
       - 7-day moving average (orange dashed line)
     - **Statistics Cards**:
       - 52-Week High (green)
       - 52-Week Low (red)
       - Volatility Score (orange) - calculated from daily returns
       - Current Price

3. **Interact with the Chart**
   - Hover over data points to see exact values
   - Chart is responsive and adjusts to window size
   - Zoom and pan features available (Chart.js default)

4. **Error Handling**
   - If a company has no data, an error message will be displayed
   - Loading states are shown while fetching data

### Dashboard Features

- **Real-time Data**: Fetches latest data from CSV files
- **Interactive Charts**: Powered by Chart.js with tooltips and hover effects
- **Responsive Design**: Works on desktop and mobile devices
- **Clean UI**: Modern gradient design with intuitive layout
- **Error Messages**: User-friendly error handling

## 📁 Project Structure

```
stock_dashboard/
├── data/                  # CSV data storage
│   ├── INFY.NS.csv       # Infosys stock data
│   └── TCS.NS.csv         # TCS stock data
├── static/                # Frontend files
│   └── index.html         # Main dashboard UI
├── main.py                # FastAPI application (493 lines)
├── data_fetch.py          # Stock data fetching utilities (138 lines)
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🔧 Key Components

### Backend (`main.py`)
- FastAPI application with RESTful API endpoints
- CSV data reading and processing
- Data validation and cleaning
- Pydantic models for structured responses
- CORS middleware for frontend access

### Data Fetching (`data_fetch.py`)
- yfinance integration for stock data
- CSV file generation with sentiment scores
- Daily return calculations
- 7-day rolling mean for sentiment scores

### Frontend (`static/index.html`)
- Chart.js integration for visualizations
- Company list loading
- Interactive stock selection
- Statistics display
- Volatility calculation

## 📊 Data Processing

### Sentiment Score Calculation
- **Formula**: `sentiment_score = daily_return.rolling(7).mean()`
- **Daily Return**: `(Close - Previous Close) / Previous Close`
- **Purpose**: Measures 7-day average momentum/trend

### Volatility Score Calculation
- **Formula**: Standard deviation of daily returns × 100
- **Purpose**: Measures price volatility over the data period

## 🛠️ Development

### Running in Development Mode

The `--reload` flag enables auto-reload:
```bash
uvicorn main:app --reload
```

This automatically restarts the server when you make code changes.

### API Documentation

FastAPI provides interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📝 Notes

- CSV files are stored in the `data/` directory
- The dashboard works with any stock symbols that have CSV files
- Live data endpoints work with any valid stock symbol from yfinance
- Sentiment scores are calculated when CSV files are generated
- All data is cleaned and validated before being returned

## 🐛 Troubleshooting

### Server won't start
- Check if port 8000 is already in use
- Verify all dependencies are installed: `pip install -r requirements.txt`

### No companies showing
- Run `python data_fetch.py` to generate CSV files
- Check that CSV files exist in the `data/` directory

### Charts not displaying
- Check browser console for JavaScript errors
- Verify Chart.js CDN is accessible
- Ensure data is being returned from API endpoints

## 📚 Dependencies

See `requirements.txt` for the complete list. Key dependencies:
- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **pandas**: Data manipulation
- **yfinance**: Stock data fetching
- **Chart.js**: Frontend charting (via CDN)

## 📄 License

This project is open source and available for educational purposes.

---

**Happy Trading! 📈**
