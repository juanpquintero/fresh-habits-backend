from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import pytest
from src.api.main import app
from src.services.gemini_service import ChallengeResponse

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_sos_challenge_endpoint_fallback():
    # If Gemini key is not set, the service is designed to gracefully fallback to a standard respirative challenge.
    # Here we assert that the endpoint responds successfully and matching the JSON schema.
    response = client.post("/api/sos-challenge", json={})
    assert response.status_code == 200
    data = response.json()
    assert "title" in data
    assert "description" in data
    assert "duration_minutes" in data
    assert "category" in data
    assert "instructions" in data
    assert isinstance(data["instructions"], list)

@patch("src.services.gemini_service.settings")
@patch("src.services.gemini_service.get_gemini_client")
def test_sos_challenge_custom_habits(mock_get_client, mock_settings):
    mock_settings.GEMINI_API_KEY = "test-api-key"
    # Mock client and async call to test prompt flow
    mock_client = AsyncMock()
    mock_get_client.return_value = mock_client
    
    mock_response = AsyncMock()
    mock_response.parsed = ChallengeResponse(
        title="Custom Challenge Title",
        description="Custom description",
        duration_minutes=4,
        category="Físico",
        instructions=["Step 1", "Step 2"]
    )
    mock_client.aio.models.generate_content.return_value = mock_response

    payload = {
        "userId": "user-456",
        "habits": [
            {"id": "habit-1", "title": "Estirarse", "category": "Físico"}
        ]
    }
    
    response = client.post("/api/sos-challenge", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Custom Challenge Title"
    assert data["duration_minutes"] == 4
    
    # Verify that the mocked client was called with correct parameters
    assert mock_client.aio.models.generate_content.call_count == 1
    call_args = mock_client.aio.models.generate_content.call_args
    assert call_args is not None
    
    # Check that contents contains our habit
    contents = call_args.kwargs.get("contents")
    assert "Estirarse" in contents
    
    # Check response schema configuration
    config = call_args.kwargs.get("config")
    assert config is not None
    assert config.response_schema == ChallengeResponse
