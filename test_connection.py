#!/usr/bin/env python3
"""
API Connection Test Script
Tests the connection between frontend and backend
"""

import requests
import json
import sys

BASE_URL = "http://localhost:5000"

def test_connection():
    """Test basic connectivity"""
    print("🔍 Testing Frontend-Backend Connection...")
    print("-" * 50)
    
    tests_passed = 0
    tests_failed = 0
    
    # Test 1: Health check
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check: PASSED")
            print(f"   Response: {response.json()}")
            tests_passed += 1
        else:
            print(f"❌ Health check: FAILED (Status: {response.status_code})")
            tests_failed += 1
    except Exception as e:
        print(f"❌ Health check: FAILED ({str(e)})")
        tests_failed += 1
    
    # Test 2: Frontend loads
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print("✅ Frontend loads: PASSED")
            print(f"   Index.html retrieved ({len(response.content)} bytes)")
            tests_passed += 1
        else:
            print(f"❌ Frontend loads: FAILED (Status: {response.status_code})")
            tests_failed += 1
    except Exception as e:
        print(f"❌ Frontend loads: FAILED ({str(e)})")
        tests_failed += 1
    
    # Test 3: Static files accessible
    try:
        response = requests.get(f"{BASE_URL}/static/css/styles.css", timeout=5)
        if response.status_code == 200:
            print("✅ Static files: PASSED")
            print(f"   CSS file retrieved ({len(response.content)} bytes)")
            tests_passed += 1
        else:
            print(f"❌ Static files: FAILED (Status: {response.status_code})")
            tests_failed += 1
    except Exception as e:
        print(f"❌ Static files: FAILED ({str(e)})")
        tests_failed += 1
    
    # Test 4: CORS headers
    try:
        response = requests.options(f"{BASE_URL}/api/login/teacher", timeout=5)
        if 'Access-Control-Allow-Origin' in response.headers:
            print("✅ CORS enabled: PASSED")
            print(f"   Allow-Origin: {response.headers.get('Access-Control-Allow-Origin')}")
            tests_passed += 1
        else:
            print("❌ CORS enabled: FAILED (No CORS headers)")
            tests_failed += 1
    except Exception as e:
        print(f"❌ CORS enabled: FAILED ({str(e)})")
        tests_failed += 1
    
    # Test 5: Database connectivity (via students endpoint)
    try:
        response = requests.get(f"{BASE_URL}/api/students", timeout=5)
        if response.status_code == 200:
            print("✅ Database accessible: PASSED")
            data = response.json()
            print(f"   Students count: {len(data.get('students', []))}")
            tests_passed += 1
        elif response.status_code == 401:
            print("✅ Database accessible: PASSED (requires auth)")
            tests_passed += 1
        else:
            print(f"❌ Database accessible: FAILED (Status: {response.status_code})")
            tests_failed += 1
    except Exception as e:
        print(f"❌ Database accessible: FAILED ({str(e)})")
        tests_failed += 1
    
    print("-" * 50)
    print(f"\n📊 Results: {tests_passed} passed, {tests_failed} failed")
    
    if tests_failed == 0:
        print("\n✅ All tests passed! System is working correctly.")
        return True
    else:
        print(f"\n⚠️  {tests_failed} test(s) failed. Please check the logs.")
        return False

if __name__ == "__main__":
    try:
        success = test_connection()
        sys.exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        print("   Is the Flask app running? (python app.py)")
        sys.exit(1)
