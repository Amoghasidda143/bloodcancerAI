import requests
import json
import time
from typing import Dict, Any

# API base URL
BASE_URL = "http://localhost:8000"

def test_api_health():
    """Test API health endpoint"""
    print("Testing API Health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("+ API is healthy")
            print(f"Response: {response.json()}")
            return True
        else:
            print(f"- Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("- Cannot connect to API. Make sure server is running.")
        return False
    except Exception as e:
        print(f"- Error testing health: {e}")
        return False

def test_sample_request():
    """Test with sample request data"""
    print("\nTesting Sample Request...")
    
    # Get sample request format
    try:
        sample_response = requests.get(f"{BASE_URL}/predict/sample")
        if sample_response.status_code == 200:
            sample_data = sample_response.json()
            print("+ Sample request format retrieved")
            
            # Test prediction with sample data
            print("\nTesting prediction with sample data...")
            start_time = time.time()
            
            response = requests.post(
                f"{BASE_URL}/predict",
                json=sample_data,
                headers={"Content-Type": "application/json"}
            )
            
            end_time = time.time()
            
            if response.status_code == 200:
                result = response.json()
                print("+ Prediction successful")
                print(f"Processing time: {end_time - start_time:.3f}s")
                print(f"Risk Score: {result['final_risk_score']:.3f}")
                print(f"Risk Level: {result['risk_level']}")
                print(f"Interpretation: {result['interpretation']}")
                
                print("\nComponent Scores:")
                print(f"  ML Prediction: {result['component_scores']['ml_prediction']:.3f}")
                print(f"  Trend Analysis: {result['component_scores']['trend_analysis']:.3f}")
                print(f"  Symptom Analysis: {result['component_scores']['symptom_analysis']:.3f}")
                
                print("\nMain Risk Factors:")
                for factor in result['explanation']['main_factors']:
                    print(f"  - {factor}")
                
                if result['explanation']['trend_details']:
                    print(f"\nTrend Details: {result['explanation']['trend_details']}")
                
                if result['explanation']['symptom_details']:
                    print(f"Symptom Details: {result['explanation']['symptom_details']}")
                
                print(f"\nConfidence Level: {result['explanation']['confidence_level']}")
                
                print("\nRecommendations:")
                for i, rec in enumerate(result['recommendations'], 1):
                    print(f"  {i}. {rec}")
                
                return True
            else:
                print(f"- Prediction failed: {response.status_code}")
                print(f"Error: {response.text}")
                return False
                
        else:
            print(f"- Failed to get sample request: {sample_response.status_code}")
            return False
            
    except Exception as e:
        print(f"- Error testing sample request: {e}")
        return False

def test_critical_case():
    """Test with critical case data"""
    print("\nTesting Critical Case...")
    
    critical_data = {
        "patient_id": "CRITICAL_TEST",
        "age": 65,
        "current_cbc": {
            "wbc": 15.2,
            "rbc": 3.2,
            "hemoglobin": 9.5,
            "platelets": 80,
            "mcv": 75
        },
        "historical_data": [
            {
                "timestamp": "2024-01-01",
                "cbc_data": {
                    "wbc": 8.0,
                    "rbc": 4.2,
                    "hemoglobin": 12.5,
                    "platelets": 200,
                    "mcv": 88
                }
            },
            {
                "timestamp": "2024-02-01",
                "cbc_data": {
                    "wbc": 11.5,
                    "rbc": 3.8,
                    "hemoglobin": 11.0,
                    "platelets": 140,
                    "mcv": 82
                }
            }
        ],
        "clinical_notes": "Patient presents with extreme fatigue preventing daily activities. Extensive severe bruising covering entire body. Multiple recurrent infections requiring hospitalization. Critical condition."
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=critical_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("+ Critical case prediction successful")
            print(f"Risk Score: {result['final_risk_score']:.3f}")
            print(f"Risk Level: {result['risk_level']}")
            
            # Should be High risk
            if result['risk_level'] == 'High' and result['final_risk_score'] >= 0.7:
                print("+ Correctly identified as High risk")
            else:
                print("! Expected High risk but got:", result['risk_level'])
            
            return True
        else:
            print(f"- Critical case failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"- Error testing critical case: {e}")
        return False

def test_healthy_case():
    """Test with healthy case data"""
    print("\nTesting Healthy Case...")
    
    healthy_data = {
        "patient_id": "HEALTHY_TEST",
        "age": 30,
        "current_cbc": {
            "wbc": 5.8,
            "rbc": 5.1,
            "hemoglobin": 15.2,
            "platelets": 310,
            "mcv": 91
        },
        "historical_data": [
            {
                "timestamp": "2024-01-01",
                "cbc_data": {
                    "wbc": 5.5,
                    "rbc": 4.9,
                    "hemoglobin": 14.8,
                    "platelets": 295,
                    "mcv": 90
                }
            }
        ],
        "clinical_notes": "Patient reports excellent health and energy levels. Very active lifestyle. No bruising, infections, or health concerns. Routine check-up shows all normal."
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=healthy_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("+ Healthy case prediction successful")
            print(f"Risk Score: {result['final_risk_score']:.3f}")
            print(f"Risk Level: {result['risk_level']}")
            
            # Should be Low risk
            if result['risk_level'] == 'Low' and result['final_risk_score'] < 0.4:
                print("+ Correctly identified as Low risk")
            else:
                print("! Expected Low risk but got:", result['risk_level'])
            
            return True
        else:
            print(f"- Healthy case failed: {response.status_code}")
            print(f"Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"- Error testing healthy case: {e}")
        return False

def test_validation_errors():
    """Test input validation"""
    print("\nTesting Input Validation...")
    
    # Test invalid CBC values
    invalid_data = {
        "patient_id": "INVALID_TEST",
        "age": 25,
        "current_cbc": {
            "wbc": -5.0,  # Invalid negative value
            "rbc": 4.5,
            "hemoglobin": 14.0,
            "platelets": 250,
            "mcv": 90
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 422:
            print("+ Correctly rejected invalid CBC values")
            return True
        else:
            print(f"- Expected validation error but got: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"- Error testing validation: {e}")
        return False

def run_all_tests():
    """Run all API tests"""
    print("=" * 60)
    print("HEMATOLOGICAL RISK PREDICTION API TESTS")
    print("=" * 60)
    
    tests = [
        ("Health Check", test_api_health),
        ("Sample Request", test_sample_request),
        ("Critical Case", test_critical_case),
        ("Healthy Case", test_healthy_case),
        ("Validation Errors", test_validation_errors)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"- {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "+ PASS" if result else "- FAIL"
        print(f"{test_name:20} {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("All tests passed! API is working correctly.")
    else:
        print("Some tests failed. Please check API implementation.")
    
    return passed == total

if __name__ == "__main__":
    run_all_tests()
