import pytest
from fastapi.testclient import TestClient
from app.models.schemas import AnalyzeRequest

class TestAnalyzeEndpoint:
    
    def test_analyze_success(self, client):
        """Test successful analysis"""
        payload = {
            "text": "Approve the budget by Friday. @John will implement.",
            "context": "slack"
        }
        
        response = client.post("/api/v1/analyze", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        assert "overall_score" in data
        assert "breakdown" in data
        assert "issues" in data
        assert 0 <= data["overall_score"] <= 100
    
    def test_analyze_empty_text(self, client):
        """Test analysis with empty text"""
        payload = {"text": "   "}
        
        response = client.post("/api/v1/analyze", json=payload)
        
        assert response.status_code == 422, "Empty text should be rejected"
    
    def test_analyze_very_long_text(self, client):
        """Test analysis with text at max length"""
        payload = {"text": "A" * 10000}
        
        response = client.post("/api/v1/analyze", json=payload)
        
        assert response.status_code == 200, "Should handle max length text"
    
    def test_analyze_exceeds_max_length(self, client):
        """Test text exceeding maximum length"""
        payload = {"text": "A" * 10001}
        
        response = client.post("/api/v1/analyze", json=payload)
        
        assert response.status_code == 422, "Should reject text over limit"
    
    def test_analyze_threshold_logic(self, client):
        """Test that threshold is correctly applied"""
        # Good text
        payload = {
            "text": "Approve the Q4 budget ($50K) by December 28. @Sarah will execute. Expected ROI: 4x.",
            "context": "email"
        }
        
        response = client.post("/api/v1/analyze", json=payload)
        data = response.json()
        
        assert data["meets_threshold"] == (data["overall_score"] >= data["required_threshold"])
        assert data["can_send"] == data["meets_threshold"]
    
    def test_executive_context_higher_threshold(self, client):
        """Test that executive context requires higher score"""
        payload = {
            "text": "We should probably consider this.",
            "context": "executive"
        }
        
        response = client.post("/api/v1/analyze", json=payload)
        data = response.json()
        
        assert data["required_threshold"] == 80, "Executive context should require 80"
    
    def test_analysis_time_reported(self, client):
        """Test that analysis time is included"""
        payload = {"text": "Test message for timing."}
        
        response = client.post("/api/v1/analyze", json=payload)
        data = response.json()
        
        assert "analysis_time_ms" in data
        assert data["analysis_time_ms"] > 0
        assert data["analysis_time_ms"] < 5000, "Should complete in under 5 seconds"
    
    def test_batch_analyze(self, client):
        """Test batch analysis endpoint"""
        texts = [
            "First message to analyze.",
            "Second message here.",
            "Third message content."
        ]
        
        response = client.post("/api/v1/analyze/batch", json=texts)
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 3
        assert len(data["results"]) == 3
    
    def test_batch_analyze_limit(self, client):
        """Test batch analysis respects limit"""
        texts = ["Message" for _ in range(60)]
        
        response = client.post("/api/v1/analyze/batch", json=texts)
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 50, "Should limit to 50 items"