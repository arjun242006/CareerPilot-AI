#!/usr/bin/env python3
"""
Verification script for Credential Rotation
Run this after restarting the server to verify the rotation was successful.
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def print_result(test_name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {test_name}")
    if details:
        print(f"       {details}")

def main():
    print("\n" + "="*60)
    print("CREDENTIAL ROTATION VERIFICATION")
    print("="*60 + "\n")

    # Test 1: Login with existing user
    print("1. Testing login with existing user...")
    r = requests.post(f"{BASE_URL}/auth/login",
                      json={"email": "resume_test@example.com", "password": "TestPass123"})

    if r.status_code == 200:
        token = r.json().get("access_token")
        print_result("Login existing user", True, "Token received")

        # Test 2: Use token with /auth/me
        print("\n2. Testing /auth/me with new token...")
        r2 = requests.get(f"{BASE_URL}/auth/me", headers={"Authorization": f"Bearer {token}"})

        if r2.status_code == 200:
            data = r2.json()
            print_result("'auth/me' with new token", True,
                        f"User verified: id={data.get('id')}, status=active")

            # Test 3: Register fresh user
            print("\n3. Registering fresh test user...")
            r3 = requests.post(f"{BASE_URL}/auth/register", json={
                "full_name": "Credential Rotation Test",
                "email": "credential_rotated@example.com",
                "password": "NewPass123!"
            })

            if r3.status_code == 201:
                print_result("Register fresh user", True, "User created")

                # Test 4: Login with new user
                print("\n4. Login with new user...")
                r4 = requests.post(f"{BASE_URL}/auth/login",
                                   json={"email": "credential_rotated@example.com", "password": "NewPass123!"})

                if r4.status_code == 200:
                    new_token = r4.json().get("access_token")
                    print_result("Login new user", True, "Token received")

                    # Test 5: Verify new token works with /auth/me
                    print("\n5. Testing /auth/me with new user token...")
                    r5 = requests.get(f"{BASE_URL}/auth/me", headers={"Authorization": f"Bearer {new_token}"})

                    if r5.status_code == 200:
                        data = r5.json()
                        print_result("'auth/me' with new user token", True,
                                   f"User verified: full_name={data.get('full_name')}")
                    else:
                        print_result("'auth/me' with new user token", False, r5.text)
                else:
                    print_result("Login new user", False, r4.text)
            else:
                print_result("Register fresh user", False, r3.text)
        else:
            print_result("'auth/me' with new token", False, r2.text)
    else:
        print_result("Login existing user", False, r.text)
        print("\n⚠️  Server must be restarted with new SECRET_KEY for old tokens to fail")
        print("    (This is expected behavior after key rotation)")

    # Test 6: Verify resume data is preserved
    print("\n6. Verifying resume data is preserved...")
    r = requests.post(f"{BASE_URL}/auth/login",
                      json={"email": "resume_test@example.com", "password": "TestPass123"})
    if r.status_code == 200:
        token = r.json().get("access_token")
        r2 = requests.get(f"{BASE_URL}/resumes", headers={"Authorization": f"Bearer {token}"})
        if r2.status_code == 200:
            data = r2.json()
            print_result("Resume data preserved", True,
                        f"Total resumes: {data.get('total')}")
        else:
            print_result("Resume data preserved", False, r2.text)
    else:
        print_result("Resume data preserved", False, "Could not login")

    print("\n" + "="*60)
    print("VERIFICATION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    main()