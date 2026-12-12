#!/usr/bin/env python3
"""
Test script for CareerPilot AI Authentication Module
Run with: python test_auth.py
"""
import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import json
import time
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "full_name": "Test User",
    "email": "test@example.com",
    "password": "TestPass123"
}
TEST_USER_2 = {
    "full_name": "Test User 2",
    "email": "test2@example.com",
    "password": "TestPass456"
}

def print_test(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"       {details}")

def test_health_check():
    """Test health check endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        success = response.status_code == 200 and response.json().get("status") == "healthy"
        print_test("Health Check", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test("Health Check", False, f"Error: {e}")
        return False

def test_register_valid_user():
    """Test registering a new valid user"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=TEST_USER,
            timeout=5
        )
        success = response.status_code == 201
        data = response.json() if success else {}
        print_test("Register Valid User", success,
                   f"Status: {response.status_code}, User ID: {data.get('id')}")
        return success, data.get('id')
    except Exception as e:
        print_test("Register Valid User", False, f"Error: {e}")
        return False, None

def test_register_duplicate_email():
    """Test registering with an already registered email"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=TEST_USER,
            timeout=5
        )
        success = response.status_code == 400
        detail = response.json().get("detail", "") if not success else ""
        print_test("Register Duplicate Email", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("Register Duplicate Email", False, f"Error: {e}")
        return False

def test_register_invalid_email():
    """Test registering with invalid email format"""
    try:
        invalid_user = {**TEST_USER, "email": "not-an-email"}
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=invalid_user,
            timeout=5
        )
        success = response.status_code == 422  # Validation error
        print_test("Register Invalid Email", success,
                   f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test("Register Invalid Email", False, f"Error: {e}")
        return False

def test_register_weak_password():
    """Test registering with weak password"""
    try:
        weak_user = {**TEST_USER, "email": "weak@example.com", "password": "weak"}
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=weak_user,
            timeout=5
        )
        success = response.status_code == 422  # Validation error
        detail = response.json().get("detail", "") if not success else ""
        print_test("Register Weak Password", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("Register Weak Password", False, f"Error: {e}")
        return False

def test_login_valid_credentials():
    """Test login with correct credentials"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": TEST_USER["email"], "password": TEST_USER["password"]},
            timeout=5
        )
        success = response.status_code == 200
        data = response.json() if success else {}
        token = data.get("access_token")
        print_test("Login Valid Credentials", success,
                   f"Status: {response.status_code}, Token: {'Yes' if token else 'No'}")
        return success, token
    except Exception as e:
        print_test("Login Valid Credentials", False, f"Error: {e}")
        return False, None

def test_login_invalid_credentials():
    """Test login with incorrect password"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": TEST_USER["email"], "password": "WrongPassword123"},
            timeout=5
        )
        success = response.status_code == 401
        detail = response.json().get("detail", "") if not success else ""
        print_test("Login Invalid Credentials", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("Login Invalid Credentials", False, f"Error: {e}")
        return False

def test_login_nonexistent_user():
    """Test login with non-existent user"""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": "nonexistent@example.com", "password": "TestPass123"},
            timeout=5
        )
        success = response.status_code == 401
        detail = response.json().get("detail", "") if not success else ""
        print_test("Login Non-existent User", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("Login Non-existent User", False, f"Error: {e}")
        return False

def test_get_me_with_valid_token(token):
    """Test accessing /auth/me with valid token"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers=headers,
            timeout=5
        )
        success = response.status_code == 200
        data = response.json() if success else {}
        print_test("GET /auth/me with Valid Token", success,
                   f"Status: {response.status_code}, Email: {data.get('email')}")
        return success
    except Exception as e:
        print_test("GET /auth/me with Valid Token", False, f"Error: {e}")
        return False

def test_get_me_without_token():
    """Test accessing /auth/me without token"""
    try:
        response = requests.get(f"{BASE_URL}/auth/me", timeout=5)
        success = response.status_code == 401
        detail = response.json().get("detail", "") if not success else ""
        print_test("GET /auth/me without Token", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("GET /auth/me without Token", False, f"Error: {e}")
        return False

def test_get_me_with_invalid_token():
    """Test accessing /auth/me with invalid token"""
    try:
        headers = {"Authorization": "Bearer invalid.token.here"}
        response = requests.get(
            f"{BASE_URL}/auth/me",
            headers=headers,
            timeout=5
        )
        success = response.status_code == 401
        detail = response.json().get("detail", "") if not success else ""
        print_test("GET /auth/me with Invalid Token", success,
                   f"Status: {response.status_code}, Detail: {detail}")
        return success
    except Exception as e:
        print_test("GET /auth/me with Invalid Token", False, f"Error: {e}")
        return False

def test_logout():
    """Test logout endpoint"""
    try:
        response = requests.post(f"{BASE_URL}/auth/logout", timeout=5)
        success = response.status_code == 200
        data = response.json() if success else {}
        print_test("Logout Endpoint", success,
                   f"Status: {response.status_code}, Message: {data.get('message')}")
        return success
    except Exception as e:
        print_test("Logout Endpoint", False, f"Error: {e}")
        return False

def test_database_persistence(user_id):
    """Test that user data persists in PostgreSQL"""
    try:
        # Direct database query
        engine = create_engine("postgresql://postgres:postgres@localhost:5432/careerpilot")
        SessionLocal = sessionmaker(bind=engine)
        db = SessionLocal()

        from app.models.user import User
        user = db.query(User).filter(User.id == user_id).first()
        db.close()

        if user:
            password_hashed = user.hashed_password.startswith("$2b$")  # bcrypt prefix
            print_test("Database Persistence", True,
                       f"User found: {user.email}, Password hashed: {password_hashed}")
            return True, password_hashed
        else:
            print_test("Database Persistence", False, "User not found in database")
            return False, False
    except Exception as e:
        print_test("Database Persistence", False, f"Error: {e}")
        return False, False

def test_password_not_in_response():
    """Test that password hash is never exposed in API responses"""
    try:
        # Register a new user and check response
        test_user = {**TEST_USER_2}
        response = requests.post(
            f"{BASE_URL}/auth/register",
            json=test_user,
            timeout=5
        )

        if response.status_code == 201:
            data = response.json()
            has_password = "hashed_password" in data or "password" in data
            print_test("Password Not in Response", not has_password,
                       f"Response keys: {list(data.keys())}")
            return not has_password
        else:
            print_test("Password Not in Response", False, "Registration failed")
            return False
    except Exception as e:
        print_test("Password Not in Response", False, f"Error: {e}")
        return False

def run_all_tests():
    """Run all authentication tests"""
    print("\n" + "="*60)
    print("CAREERPILOT AI - AUTHENTICATION MODULE TESTS")
    print("="*60 + "\n")

    results = {}

    # Test 1: Health check
    results["health_check"] = test_health_check()

    # Test 2: Register valid user
    results["register_valid"], user_id = test_register_valid_user()

    # Test 3: Register duplicate email
    results["register_duplicate"] = test_register_duplicate_email()

    # Test 4: Register invalid email
    results["register_invalid_email"] = test_register_invalid_email()

    # Test 5: Register weak password
    results["register_weak_password"] = test_register_weak_password()

    # Test 6: Login valid credentials
    results["login_valid"], token = test_login_valid_credentials()

    # Test 7: Login invalid credentials
    results["login_invalid"] = test_login_invalid_credentials()

    # Test 8: Login non-existent user
    results["login_nonexistent"] = test_login_nonexistent_user()

    # Test 9: GET /auth/me with valid token
    if token:
        results["me_valid_token"] = test_get_me_with_valid_token(token)
    else:
        results["me_valid_token"] = False
        print_test("GET /auth/me with Valid Token", False, "No token available")

    # Test 10: GET /auth/me without token
    results["me_no_token"] = test_get_me_without_token()

    # Test 11: GET /auth/me with invalid token
    results["me_invalid_token"] = test_get_me_with_invalid_token()

    # Test 12: Logout
    results["logout"] = test_logout()

    # Test 13: Database persistence
    if user_id:
        results["db_persistence"], results["password_hashed"] = test_database_persistence(user_id)
    else:
        results["db_persistence"] = False
        results["password_hashed"] = False

    # Test 14: Password not in response
    results["password_not_exposed"] = test_password_not_in_response()

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"  {status} {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")

    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)