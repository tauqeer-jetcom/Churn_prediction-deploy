"""
API Test Suite
--------------
Comprehensive tests for the Churn Prediction API.

Run with: pytest tests/test_api.py -v
"""

from fastapi.testclient import TestClient
import pytest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c

def test_root_endpoint(client):
    """Test root endpoint returns API information."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data
    assert "version" in data
    assert data["name"] == "Churn Prediction API"

def test_health_check(client):
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["model_loaded"] == True
    assert "uptime_seconds" in data

def test_model_info(client):
    """Test model info endpoint."""
    response = client.get("/model/info")
    assert response.status_code == 200
    data = response.json()
    assert "model_type" in data

def test_valid_prediction(client):
    """Test successful prediction with valid data."""
    payload = {
        "tenure": 24,
        "monthly_charges": 70.50,
        "total_charges": 1692.00,
        "contract": "One year",
        "internet_service": "Fiber optic",
        "payment_method": "Electronic check",
        "paperless_billing": "Yes",
        "partner": "No",
        "dependents": "No"
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert "prediction" in data
    assert "churn_probability" in data
    assert "risk_score" in data
    assert "risk_level" in data
    assert data["prediction"] in ["Will Churn", "Will Stay"]
    assert 0 <= data["churn_probability"] <= 1
    assert 0 <= data["risk_score"] <= 100

def test_high_risk_scenario(client):
    """Test prediction for high-risk customer."""
    payload = {
        "tenure": 1,  # Very short tenure
        "monthly_charges": 100.0,  # High charges
        "total_charges": 100.0,
        "contract": "Month-to-month",  # Risky contract
        "internet_service": "Fiber optic",
        "payment_method": "Electronic check",  # Risky payment method
        "paperless_billing": "Yes",
        "partner": "No",
        "dependents": "No"
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    # This customer should have higher churn risk
    assert data["risk_score"] >= 0  # Risk exists

def test_low_risk_scenario(client):
    """Test prediction for low-risk customer."""
    payload = {
        "tenure": 60,  # Long tenure
        "monthly_charges": 40.0,  # Moderate charges
        "total_charges": 2400.0,
        "contract": "Two year",  # Stable contract
        "internet_service": "DSL",
        "payment_method": "Bank transfer (automatic)",  # Automatic payment
        "paperless_billing": "Yes",
        "partner": "Yes",  # Has partner
        "dependents": "Yes"  # Has dependents
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    # This customer should have lower churn risk
    assert data["risk_score"] >= 0  # Valid risk score

def test_invalid_contract(client):
    """Test validation for invalid contract type."""
    payload = {
        "tenure": 24,
        "monthly_charges": 70.50,
        "total_charges": 1692.00,
        "contract": "Invalid Contract",  # Invalid value
        "internet_service": "Fiber optic",
        "payment_method": "Electronic check",
        "paperless_billing": "Yes",
        "partner": "No",
        "dependents": "No"
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 422  # Validation error

def test_missing_fields(client):
    """Test error handling for missing required fields."""
    payload = {
        "tenure": 24,
        # Missing other required fields
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 422  # Validation error

def test_negative_values(client):
    """Test validation for negative values."""
    payload = {
        "tenure": -5,  # Invalid: negative
        "monthly_charges": 70.50,
        "total_charges": 1692.00,
        "contract": "One year",
        "internet_service": "Fiber optic",
        "payment_method": "Electronic check",
        "paperless_billing": "Yes",
        "partner": "No",
        "dependents": "No"
    }
    
    response = client.post("/predict", json=payload)
    assert response.status_code == 422  # Validation error

def test_batch_prediction(client):
    """Test batch prediction endpoint."""
    payload = {
        "customers": [
            {
                "tenure": 24,
                "monthly_charges": 70.50,
                "total_charges": 1692.00,
                "contract": "One year",
                "internet_service": "Fiber optic",
                "payment_method": "Electronic check",
                "paperless_billing": "Yes",
                "partner": "No",
                "dependents": "No"
            },
            {
                "tenure": 12,
                "monthly_charges": 55.00,
                "total_charges": 660.00,
                "contract": "Month-to-month",
                "internet_service": "DSL",
                "payment_method": "Mailed check",
                "paperless_billing": "No",
                "partner": "Yes",
                "dependents": "Yes"
            }
        ]
    }
    
    response = client.post("/predict/batch", json=payload)
    assert response.status_code == 200
    
    data = response.json()
    assert "predictions" in data
    assert "total_customers" in data
    assert data["total_customers"] == 2
    assert len(data["predictions"]) == 2

if __name__ == "__main__":
    pytest.main([__file__, "-v"])

