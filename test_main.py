"""
Test suite for FastAPI stock dashboard application.
Uses FastAPI's TestClient for testing API endpoints.
"""

from fastapi.testclient import TestClient
from main import app

# Create TestClient instance
client = TestClient(app)


def test_companies_returns_list():
    """
    Test that /companies endpoint returns a list of company symbols.
    """
    response = client.get("/companies")
    
    # Check status code
    assert response.status_code == 200
    
    # Check response is a list
    data = response.json()
    assert isinstance(data, list)
    
    # Check list contains strings (company symbols)
    if len(data) > 0:
        assert all(isinstance(symbol, str) for symbol in data)
        print(f"✅ /companies returns list with {len(data)} companies: {data}")


def test_data_symbol_returns_valid_json():
    """
    Test that /data/{symbol} endpoint returns valid JSON with required fields.
    """
    # Use a known symbol from the data directory
    symbol = "INFY.NS"
    
    response = client.get(f"/data/{symbol}")
    
    # Check status code
    assert response.status_code == 200
    
    # Check response is valid JSON
    data = response.json()
    assert isinstance(data, dict)
    
    # Check required fields exist
    assert "symbol" in data
    assert "data" in data
    assert data["symbol"] == symbol
    assert isinstance(data["data"], list)
    
    # Check data points have required fields
    if len(data["data"]) > 0:
        first_point = data["data"][0]
        required_fields = ["date", "open", "high", "low", "close", "volume"]
        for field in required_fields:
            assert field in first_point
        
        print(f"✅ /data/{symbol} returns valid JSON with {len(data['data'])} data points")


def test_summary_symbol_returns_high_low_average():
    """
    Test that /summary/{symbol} endpoint returns high, low, and average values.
    """
    # Use a known symbol from the data directory
    symbol = "TCS.NS"
    
    response = client.get(f"/summary/{symbol}")
    
    # Check status code
    assert response.status_code == 200
    
    # Check response is valid JSON
    data = response.json()
    assert isinstance(data, dict)
    
    # Check required fields exist
    assert "symbol" in data
    assert "week_52_high" in data
    assert "week_52_low" in data
    assert "average_close" in data
    
    # Check values are numeric (float)
    assert isinstance(data["week_52_high"], (int, float))
    assert isinstance(data["week_52_low"], (int, float))
    assert isinstance(data["average_close"], (int, float))
    
    # Check logical relationships
    assert data["week_52_high"] >= data["week_52_low"], "52-week high should be >= 52-week low"
    assert data["week_52_high"] > 0, "52-week high should be positive"
    assert data["week_52_low"] > 0, "52-week low should be positive"
    assert data["average_close"] > 0, "Average close should be positive"
    
    print(f"✅ /summary/{symbol} returns high: {data['week_52_high']}, low: {data['week_52_low']}, average: {data['average_close']}")


if __name__ == "__main__":
    """
    Run tests directly with Python.
    """
    print("Running tests...")
    print("=" * 50)
    
    try:
        test_companies_returns_list()
        print("-" * 50)
        
        test_data_symbol_returns_valid_json()
        print("-" * 50)
        
        test_summary_symbol_returns_high_low_average()
        print("-" * 50)
        
        print("✅ All tests passed!")
        
    except AssertionError as e:
        print(f"❌ Test failed: {e}")
    except Exception as e:
        print(f"❌ Error running tests: {e}")

