import pytest
import requests
import uuid

API_URL = "http://localhost:8000"
TOKEN = "1234567890"

"""Headers with authentication token"""
@pytest.fixture
def headers_with_auth():
    return {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {TOKEN}"
    }

"""Headers without authentication token"""
@pytest.fixture
def headers_no_auth():
    return {
        "Content-Type": "application/json"
    }

"""Sample note data for testing"""
@pytest.fixture
def sample_note():
    return {
        "patient_id": f"patient_{uuid.uuid4().hex[:8]}",
        "note": "Patient has headache and feels tired"
    }

"""Test 1: Check if API is running"""
def test_api_is_running():
    response = requests.get(f"{API_URL}/")
    assert response.status_code == 200
    assert "running" in response.text.lower()

"""Test 2: Successfully add a note"""
def test_add_note_success(headers_with_auth, sample_note):
    response = requests.post(f"{API_URL}/add_note", json=sample_note, headers=headers_with_auth)
    
    # Check if note was added
    assert response.status_code == 201
    assert "added successfully" in response.json()["message"]
    print(f"Added note for patient: {sample_note['patient_id']}")

"""Test 3: Try to add note without authentication"""
def test_add_note_no_token(headers_no_auth, sample_note):
    response = requests.post(f"{API_URL}/add_note", json=sample_note, headers=headers_no_auth)
    
    assert response.status_code == 403
    print("✓ Correctly rejected request without token")

"""Test 4: Try to add note with wrong token"""
def test_add_note_wrong_token(sample_note):
    wrong_headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer wrong_token_123"
    }
    response = requests.post(f"{API_URL}/add_note", json=sample_note, headers=wrong_headers)
    
    assert response.status_code == 401
    print("✓ Correctly rejected request with wrong token")

"""Test 5: Try to add note with empty patient ID"""
def test_add_note_empty_patient_id(headers_with_auth):
    bad_note = {
        "patient_id": "",
        "note": "This note has no patient ID"
    }
    response = requests.post(f"{API_URL}/add_note", json=bad_note, headers=headers_with_auth)
    
    assert response.status_code == 400
    print("✓ Correctly rejected note with empty patient ID")

"""Test 6: Try to add note with empty note text"""
def test_add_note_empty_note(headers_with_auth):
    bad_note = {
        "patient_id": "test_patient_123",
        "note": ""
    }
    response = requests.post(f"{API_URL}/add_note", json=bad_note, headers=headers_with_auth)
    
    assert response.status_code == 400
    print("✓ Correctly rejected note with empty text")

"""Test 7: Try to add note with missing required fields"""
def test_add_note_missing_fields(headers_with_auth):
    
    # Missing patient_id field
    response1 = requests.post(f"{API_URL}/add_note", json={"note": "Missing patient ID"}, headers=headers_with_auth)
    assert response1.status_code == 422  # Validation error
    
    # Missing note field
    response2 = requests.post(f"{API_URL}/add_note", json={"patient_id": "test123"}, headers=headers_with_auth)
    assert response2.status_code == 422  # Validation error
    
    print("✓ Correctly rejected requests with missing fields")
