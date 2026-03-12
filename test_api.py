"""
API Test Script - Phase 2 Backend
Tests all API endpoints with sample data
"""

import requests
import json
import numpy as np
from datetime import datetime

# Backend URL
BASE_URL = "http://localhost:8000"


def generate_normal_activity_data():
    """Generate synthetic normal activity sensor data (walking)."""
    np.random.seed(42)
    window_size = 100
    
    sensor_data = []
    for i in range(window_size):
        reading = {
            "acc_x": np.random.normal(0.1, 0.5),
            "acc_y": np.random.normal(9.8, 0.3),  # Gravity
            "acc_z": np.random.normal(0.1, 0.5),
            "gyro_x": np.random.normal(0.0, 0.1),
            "gyro_y": np.random.normal(0.0, 0.1),
            "gyro_z": np.random.normal(0.0, 0.1)
        }
        sensor_data.append(reading)
    
    return sensor_data


def generate_accident_data():
    """Generate synthetic accident sensor data (sudden impact)."""
    np.random.seed(123)
    window_size = 100
    
    sensor_data = []
    for i in range(window_size):
        # Normal activity for first 30 samples
        if i < 30:
            reading = {
                "acc_x": np.random.normal(0.1, 0.5),
                "acc_y": np.random.normal(9.8, 0.3),
                "acc_z": np.random.normal(0.1, 0.5),
                "gyro_x": np.random.normal(0.0, 0.1),
                "gyro_y": np.random.normal(0.0, 0.1),
                "gyro_z": np.random.normal(0.0, 0.1)
            }
        # Sudden impact in middle
        elif i < 50:
            reading = {
                "acc_x": np.random.normal(50.0, 20.0),  # Sudden spike
                "acc_y": np.random.normal(30.0, 15.0),
                "acc_z": np.random.normal(40.0, 18.0),
                "gyro_x": np.random.normal(10.0, 5.0),
                "gyro_y": np.random.normal(8.0, 4.0),
                "gyro_z": np.random.normal(9.0, 4.5)
            }
        # Recovery
        else:
            reading = {
                "acc_x": np.random.normal(0.5, 2.0),
                "acc_y": np.random.normal(9.8, 1.0),
                "acc_z": np.random.normal(0.5, 2.0),
                "gyro_x": np.random.normal(0.0, 0.5),
                "gyro_y": np.random.normal(0.0, 0.5),
                "gyro_z": np.random.normal(0.0, 0.5)
            }
        sensor_data.append(reading)
    
    return sensor_data


def test_health_endpoint():
    """Test /health endpoint."""
    print("\n" + "=" * 70)
    print("TEST 1: Health Check Endpoint")
    print("=" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/health")
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("✓ Health check passed")
            return True
        else:
            print("✗ Health check failed")
            return False
            
    except requests.exceptions.ConnectionError:
        print("✗ ERROR: Cannot connect to backend")
        print("  Make sure the server is running: uvicorn main:app --reload")
        return False
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False


def test_model_info_endpoint():
    """Test /model-info endpoint."""
    print("\n" + "=" * 70)
    print("TEST 2: Model Info Endpoint")
    print("=" * 70)
    
    try:
        response = requests.get(f"{BASE_URL}/model-info")
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        print(json.dumps(response.json(), indent=2))
        
        if response.status_code == 200:
            print("✓ Model info retrieved successfully")
            return True
        else:
            print("✗ Failed to get model info")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False


def test_predict_normal_activity():
    """Test /predict endpoint with normal activity data."""
    print("\n" + "=" * 70)
    print("TEST 3: Predict - Normal Activity (Walking)")
    print("=" * 70)
    
    try:
        # Generate normal sensor data
        sensor_data = generate_normal_activity_data()
        
        # Create request payload
        payload = {
            "sensor_data": sensor_data,
            "gps_location": {
                "latitude": 17.385044,
                "longitude": 78.486671
            },
            "device_id": "test_device_001"
        }
        
        # Make request
        response = requests.post(
            f"{BASE_URL}/predict",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        result = response.json()
        print(json.dumps(result, indent=2))
        
        if response.status_code == 200:
            if not result.get('accident_detected', True):
                print("✓ Correctly classified as normal activity")
                return True
            else:
                print("⚠ False positive: Classified as accident")
                return False
        else:
            print("✗ Prediction failed")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False


def test_predict_accident():
    """Test /predict endpoint with accident data."""
    print("\n" + "=" * 70)
    print("TEST 4: Predict - Accident Scenario")
    print("=" * 70)
    
    try:
        # Generate accident sensor data
        sensor_data = generate_accident_data()
        
        # Create request payload
        payload = {
            "sensor_data": sensor_data,
            "gps_location": {
                "latitude": 17.385044,
                "longitude": 78.486671
            },
            "device_id": "test_device_002"
        }
        
        # Make request
        response = requests.post(
            f"{BASE_URL}/predict",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response:")
        result = response.json()
        print(json.dumps(result, indent=2))
        
        if response.status_code == 200:
            if result.get('accident_detected', False):
                print("✓ Correctly detected accident")
                print(f"  Probability: {result.get('probability', 0):.4f}")
                if result.get('alert_sent', False):
                    print("  ⚠️ Alert was sent!")
                else:
                    print("  ℹ️ Alert not sent (check .env configuration)")
                return True
            else:
                print("⚠ False negative: Should have detected accident")
                return False
        else:
            print("✗ Prediction failed")
            return False
            
    except Exception as e:
        print(f"✗ ERROR: {e}")
        return False


def run_all_tests():
    """Run all API tests."""
    print("\n" + "=" * 70)
    print("ACCIDENT DETECTION API - TEST SUITE")
    print("=" * 70)
    print(f"Testing backend at: {BASE_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = []
    
    # Run tests
    results.append(("Health Check", test_health_endpoint()))
    results.append(("Model Info", test_model_info_endpoint()))
    results.append(("Normal Activity", test_predict_normal_activity()))
    results.append(("Accident Detection", test_predict_accident()))
    
    # Summary
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{test_name:.<50} {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for _, passed in results if passed)
    
    print(f"\nResults: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️ {total_tests - passed_tests} test(s) failed")
    
    print("=" * 70)


if __name__ == "__main__":
    run_all_tests()
