"""
Test script for NandiVision AI API
"""

import requests
import json
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8000"

def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_get_breeds():
    """Test get breeds endpoint"""
    print("\nTesting get breeds...")
    try:
        response = requests.get(f"{BASE_URL}/breeds")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Supported breeds: {len(data['breeds'])}")
        print(f"Breeds: {data['breeds']}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_model_info():
    """Test model info endpoint"""
    print("\nTesting model info...")
    try:
        response = requests.get(f"{BASE_URL}/model-info")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def test_prediction_with_sample():
    """Test prediction with a sample image"""
    print("\nTesting prediction...")
    
    # Create a simple test image if none exists
    try:
        from PIL import Image
        import io
        
        # Create a simple test image
        img = Image.new('RGB', (224, 224), color='brown')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        
        files = {'file': ('test_cow.jpg', img_bytes, 'image/jpeg')}
        response = requests.post(f"{BASE_URL}/predict", files=files)
        
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Predicted breed: {data['breed']}")
            print(f"Confidence: {data['confidence']}%")
            print(f"Success: {data['success']}")
        else:
            print(f"Error response: {response.text}")
        
        return response.status_code == 200
        
    except Exception as e:
        print(f"Error: {e}")
        return False

def run_all_tests():
    """Run all API tests"""
    print("=" * 50)
    print("NandiVision AI API Test Suite")
    print("=" * 50)
    
    tests = [
        ("Health Check", test_health_check),
        ("Get Breeds", test_get_breeds),
        ("Model Info", test_model_info),
        ("Prediction", test_prediction_with_sample)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'-' * 30}")
        result = test_func()
        results.append((test_name, result))
        print(f"{test_name}: {'PASS' if result else 'FAIL'}")
    
    print(f"\n{'=' * 50}")
    print("Test Results Summary:")
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")

if __name__ == "__main__":
    run_all_tests()