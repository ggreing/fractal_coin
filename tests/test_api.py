import pytest
from fastapi.testclient import TestClient
from src.main import app
from unittest.mock import MagicMock, patch
import pandas as pd

client = TestClient(app)

@pytest.fixture
def mock_market_data():
    return pd.DataFrame({'close': [1, 2, 3, 4, 5] * 100, 'timestamp': range(500)})

@patch('src.interface.api.get_market_data')
def test_analyze_endpoint(mock_get_data, mock_market_data):
    # Mock the data fetcher
    mock_market_data.set_index('timestamp', inplace=True)
    mock_get_data.return_value = mock_market_data

    response = client.post("/api/v1/analyze", json={
        "segment": [1, 2, 3, 4, 5],
        "metric": "pearson"
    })

    assert response.status_code == 200
    data = response.json()
    assert "candidates" in data
    assert "ai_analysis" in data
    assert len(data["candidates"]) > 0

def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
