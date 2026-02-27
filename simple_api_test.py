import requests
import json

# Simple test to check if API is working
BASE_URL = "http://localhost:8000"

def test_simple_request():
    """Test a simple prediction request"""
    print("Testing Simple API Request...")
    
    # Simple test data
    test_data = {
        "patient_id": "SIMPLE_TEST",
        "age": 45,
        "current_cbc": {
            "wbc": 8.5,
            "rbc": 4.2,
            "hemoglobin": 12.8,
            "platelets": 180,
            "mcv": 87
        },
        "clinical_notes": "Patient reports moderate fatigue and some bruising."
    }
    
    try:
        print("Sending request to API...")
        response = requests.post(
            f"{BASE_URL}/predict",
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS! API Response:")
            print(json.dumps(result, indent=2))
            return True
        else:
            print(f"Error Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"Exception occurred: {e}")
        return False

if __name__ == "__main__":
    test_simple_request()
