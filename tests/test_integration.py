"""
Integration tests: Test API + Frontend together
"""

import pytest
import requests
import json

API_URL = "http://127.0.0.1:8000"

class TestIntegration:
    """Integration tests for complete system"""
    
    def test_api_is_running(self):
        """Verify API is accessible"""
        response = requests.get(f"{API_URL}/health")
        assert response.status_code == 200
        assert "status" in response.json()
    
    def test_claim_analysis_workflow(self):
        """Test complete claim analysis"""
        claim = {
            "claim_id": "TEST001",
            "policy_number": "POL999",
            "claim_amount": 5000,
            "vehicle_year": 2020,
            "previous_claims": 0,
            "years_as_customer": 3,
            "clean_driving_record": True,
            "injury_count": 0,
            "repair_cost": 3000
        }
        
        # Analyze claim
        response = requests.post(
            f"{API_URL}/analyze/claim",
            json=claim
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "decision" in data
        assert "confidence" in data
    
    def test_batch_processing(self):
        """Test batch claims processing"""
        claims = [
            {
                "claim_id": f"BATCH{i}",
                "policy_number": f"POL{i}",
                "claim_amount": 5000 + i*1000,
                "vehicle_year": 2020,
                "previous_claims": 0,
                "years_as_customer": 1,
                "clean_driving_record": True,
                "injury_count": 0,
                "repair_cost": 3000
            }
            for i in range(3)
        ]
        
        response = requests.post(
            f"{API_URL}/analyze/batch",
            json=claims
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["total_processed"] == 3

# Run tests
if __name__ == "__main__":
    # Run with: pytest tests/test_integration.py
    pytest.main([__file__, "-v"])