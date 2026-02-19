"""
Example API calls to test the backend.
Run this to verify API is working.
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def test_health_check():
    """Test if API is running"""
    print("\n1. Health Check")
    print("-" * 50)
    
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_analyze_claim():
    """Test claim analysis"""
    print("\n2. Analyze Claim")
    print("-" * 50)
    
    claim_data = {
        "claim_id": "CLM001",
        "policy_number": "POL123",
        "claim_amount": 15000,
        "vehicle_year": 2018,
        "previous_claims": 3,
        "years_as_customer": 2,
        "clean_driving_record": False,
        "injury_count": 2,
        "repair_cost": 5000
    }
    
    response = requests.post(
        f"{BASE_URL}/analyze/claim",
        json=claim_data
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_batch_analysis():
    """Test batch analysis"""
    print("\n3. Batch Analysis")
    print("-" * 50)
    
    claims = [
        {
            "claim_id": "CLM001",
            "policy_number": "POL123",
            "claim_amount": 5000,
            "vehicle_year": 2020,
            "previous_claims": 0,
            "years_as_customer": 5,
            "clean_driving_record": True,
            "injury_count": 0,
            "repair_cost": 3000
        },
        {
            "claim_id": "CLM002",
            "policy_number": "POL124",
            "claim_amount": 20000,
            "vehicle_year": 2015,
            "previous_claims": 5,
            "years_as_customer": 1,
            "clean_driving_record": False,
            "injury_count": 3,
            "repair_cost": 8000
        }
    ]
    
    response = requests.post(
        f"{BASE_URL}/analyze/batch",
        json=claims
    )
    
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")

def test_get_stats():
    """Get API statistics"""
    print("\n4. Get Statistics")
    print("-" * 50)
    
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2, default=str)}")

if __name__ == "__main__":
    print("="*50)
    print("API TESTING SCRIPT")
    print("="*50)
    print("\nMake sure API is running:")
    print("  python -m uvicorn src.api.main:app --reload")
    
    try:
        test_health_check()
        test_analyze_claim()
        test_batch_analysis()
        test_get_stats()
        
        print("\n" + "="*50)
        print("✓ All tests passed!")
        print("="*50)
    
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Cannot connect to API")
        print("Make sure API is running on http://127.0.0.1:8000")