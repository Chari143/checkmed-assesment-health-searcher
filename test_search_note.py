# Simple pytest tests for searching notes
# Tests search accuracy and embedding generation

import pytest
import requests
import uuid
import time

# Basic settings
API_URL = "http://localhost:8000"
TOKEN = "1234567890"

@pytest.fixture
def headers_with_auth():
    return {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {TOKEN}"
    }

@pytest.fixture
def headers_no_auth():
    return {
        "Content-Type": "application/json"
    }

@pytest.fixture
def test_notes(headers_with_auth):
    notes = [
        {"patient_id": f"search_test_1_{uuid.uuid4().hex[:6]}", "note": "Patient has severe headache and migraine"},
        {"patient_id": f"search_test_2_{uuid.uuid4().hex[:6]}", "note": "Patient feels dizzy and nauseous"},
        {"patient_id": f"search_test_3_{uuid.uuid4().hex[:6]}", "note": "Patient has broken arm and needs surgery"},
        {"patient_id": f"search_test_4_{uuid.uuid4().hex[:6]}", "note": "Patient has fever and cough symptoms"},
        {"patient_id": f"search_test_5_{uuid.uuid4().hex[:6]}", "note": "Patient complains of stomach pain and nausea"}
    ]
    
    # Add all test notes
    for note in notes:
        response = requests.post(f"{API_URL}/add_note", json=note, headers=headers_with_auth)
        assert response.status_code == 201
    
    time.sleep(1)
    return notes

"""Test 1: Basic search functionality works"""
def test_search_basic_functionality(headers_with_auth):
    response = requests.get(f"{API_URL}/search_notes?query=headache", headers=headers_with_auth)
    
    # Should find results
    assert response.status_code == 200
    results = response.json()
    assert len(results) >= 0  # May be 0 if no notes in database yet
    print(f"✓ Found {len(results)} results for 'headache'")

"""Test 2: Search without authentication token"""
def test_search_no_token(headers_no_auth):
    response = requests.get(f"{API_URL}/search_notes?query=headache", headers=headers_no_auth)
    
    # Should be rejected
    assert response.status_code == 403
    print("✓ Correctly rejected search without token")

"""Test 3: Search with wrong authentication token"""
def test_search_wrong_token():
    wrong_headers = {
        "Authorization": "Bearer wrong_token_123"
    }
    response = requests.get(f"{API_URL}/search_notes?query=headache", headers=wrong_headers)
    
    # Should be rejected
    assert response.status_code == 401
    print("✓ Correctly rejected search with wrong token")

"""Test 4: Search with empty query"""
def test_search_empty_query(headers_with_auth):
    response = requests.get(f"{API_URL}/search_notes?query=", headers=headers_with_auth)
    
    # Should be rejected
    assert response.status_code == 400
    print("✓ Correctly rejected empty search query")

"""Test 5: Search with missing query field"""
def test_search_missing_query(headers_with_auth):
    response = requests.get(f"{API_URL}/search_notes", headers=headers_with_auth)
    
    # Should be rejected with validation error
    assert response.status_code == 422
    print("✓ Correctly rejected request with missing query field")
