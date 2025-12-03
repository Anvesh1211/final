"""Test script to verify fixes for OCR and authentication"""
import os
import sys
import requests
import json
from pathlib import Path

# Add the current directory to the path so we can import from app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Test configuration
BASE_URL = "http://localhost:8000/api/v1"
TEST_USER = {
    "name": "Test User",
    "email": "testuser@example.com",
    "password": "password123"
}
TEST_IMAGE = "test_bill.jpg"  # You'll need to create this file

def test_health():
    """Test the health endpoint"""
    print("\n=== Testing Health Endpoint ===")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Status code: {response.status_code}")
    print(f"Response: {response.json()}")
    return response.status_code == 200

def test_registration():
    """Test user registration"""
    print("\n=== Testing User Registration ===")
    response = requests.post(
        f"{BASE_URL}/auth/register",
        json=TEST_USER
    )
    print(f"Status code: {response.status_code}")
    if response.status_code == 200:
        print("Registration successful")
        return response.json()
    elif response.status_code == 400 and "already registered" in response.json().get("detail", ""):
        print("User already exists, trying login instead")
        return test_login()
    else:
        print(f"Registration failed: {response.json()}")
        return None

def test_login():
    """Test user login"""
    print("\n=== Testing User Login ===")
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json={
            "email": TEST_USER["email"],
            "password": TEST_USER["password"]
        }
    )
    print(f"Status code: {response.status_code}")
    if response.status_code == 200:
        print("Login successful")
        return response.json()
    else:
        print(f"Login failed: {response.json()}")
        return None

def test_ocr(auth_token=None):
    """Test OCR functionality"""
    print("\n=== Testing OCR Functionality ===")
    
    # Check if test image exists
    image_path = Path(TEST_IMAGE)
    if not image_path.exists():
        print(f"Test image not found: {TEST_IMAGE}")
        return False
    
    # Upload the image
    headers = {}
    if auth_token:
        headers["Authorization"] = f"Bearer {auth_token}"
    
    with open(image_path, "rb") as f:
        files = {"file": (image_path.name, f, "image/jpeg")}
        response = requests.post(
            f"{BASE_URL}/upload",
            files=files,
            headers=headers
        )
    
    print(f"Upload status code: {response.status_code}")
    if response.status_code != 200:
        print(f"Upload failed: {response.json()}")
        return False
    
    file_id = response.json().get("file_id")
    
    # Extract data from the image
    response = requests.post(
        f"{BASE_URL}/extract/{file_id}",
        headers=headers
    )
    
    print(f"Extract status code: {response.status_code}")
    if response.status_code == 200:
        print(f"Extracted data: {json.dumps(response.json(), indent=2)}")
        return True
    else:
        print(f"Extraction failed: {response.json() if response.content else 'No content'}")
        return False

def main():
    """Run all tests"""
    # Test health endpoint
    if not test_health():
        print("Health check failed, make sure the server is running")
        return
    
    # Test registration and login
    auth_data = test_registration()
    if not auth_data:
        print("Authentication failed, cannot proceed with OCR test")
        return
    
    # Extract token
    auth_token = auth_data.get("access_token")
    
    # Test OCR
    if not test_ocr(auth_token):
        print("OCR test failed")
    else:
        print("All tests passed!")

if __name__ == "__main__":
    main()
