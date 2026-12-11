import json
from pathlib import Path

import requests
import pytest

BASE_URL = "http://localhost:8081"

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures/customers.json"
)


@pytest.fixture
def customers():
    return json.loads(
        FIXTURE_PATH.read_text(encoding="utf-8")
    )

def test_normal(customers):
    """TC-001: Happy path."""
    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    assert response.json() == [
        {
            "customerId": 101,
            "fullName": "Ana Lee",
            "email": "ana@example.test"
        },
        {
            "customerId": 103,
            "fullName": "Jo Kim",
            "email": "jo@example.test"
        }
    ]

def test_normal(customers):
    """TC-001: Happy path."""
    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    assert response.json() == [
        {
            "customerId": 101,
            "fullName": "Ana Lee",
            "email": "ana@example.test"
        },
        {
            "customerId": 103,
            "fullName": "Jo Kim",
            "email": "jo@example.test"
        }
    ]

def test_all_customers_inactive(customers):
    """TC-002: Verify that the filtering logic works when no customers qualify for inclusion."""
    for customer in customers:
        customer["active"] = False

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    assert response.json() == []

def test_empty_customer_array(customers):
    """TC-003: Verify that the application can process a valid request containing zero customer records."""
    customers.clear()
    customers = []

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    assert response.json() == []

def test_missing_customer_id(customers):
    """TC-004: Verify that required customer IDs are enforced."""
    """DEF-001: Customer ID is a required field"""
    del customers[0]["id"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400

def test_invalid_customer_ID_data_type(customers):
    """TC-005: Verify that customer IDs must be integers."""
    """DEF-002: Customer ID must be an integer"""
    customers[0]["id"] = "abc"

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400

def test_missing_active_flag(customers):
    """TC-006: Verify that the active flag is required."""
    """DEF-003: Active flag is a required field"""
    del customers[0]["active"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400

def test_duplicate_customer_ids(customers):
    """TC-007: Verify that duplicate customer IDs are not allowed."""
    """DEF-004: Customer IDs must be unique"""
    for customer in customers:
            customer["id"] = customers[0]["id"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400

def test_malformed_json(customers):
    """TC-008: Verify that malformed JSON is handled correctly."""
    """DEF-005: JSON must be well-formed"""

    malformed_json = '[{"id": 101}'
    
    response = requests.post(
        f"{BASE_URL}/customers",
        data=malformed_json,
        headers={"Content-Type": "application/json"},
        timeout=5
    )

    assert response.status_code == 400

def test_invalid_payload_structure(customers):
    """TC-009: Verify that the API enforces the expected structure of its incoming payload."""
    """DEF-006: Incorrect JSON Payload Structure"""
    invalid_payload = customers[0]

    
    response = requests.post(
        f"{BASE_URL}/customers",
        json=invalid_payload,
        timeout=5
    )

    assert response.status_code == 400

def test_special_characters(customers):
    """TC-010: Verify that the integration preserves international characters during data transformation."""
    customers[0]["firstName"] = "José"
    customers[0]["lastName"] = "García"

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

def test_large_payload(customers):
    """TC-011: Verify that the integration can correctly process a large batch of customer records without losing or corrupting data."""
    customers = [
    {
        "id": i,
        "firstName": f"First{i}",
        "lastName": f"Last{i}",
        "email": f"customer{i}@example.test",
        "active": True
    }
    for i in range(1, 1001)
    ]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    data = response.json()

    """Confirm that there are 1000 records in the response."""
    assert len(data) == 1000

    """Or you could assert that the length of the response matches the length of the input customers list."""
    assert len(data) == len(customers)

    """Using sets, we ensure that all unique customer IDs from the input are present in the output. This is a more robust check than just comparing lengths, as it ensures that no records were lost or duplicated."""
    expected_ids = {customer["id"] for customer in customers}
    actual_ids = {customer["customerId"] for customer in data}

    assert actual_ids == expected_ids

    """Confirm that there are no duplicate customer IDs in the response. This works because sets cannot contain duplicate values, so if there were duplicates, the lengths of the two sets would not match."""
    assert len(actual_ids) == len(data), "Duplicate customer IDs found"

    # Create lookup dictionary
    original_customers = {
        c["id"]: c for c in customers
    }

    # Assert individual record integrity
    for customer in data:
        original = original_customers[customer["customerId"]]

        expected_name = (
            original["firstName"] + " " + original["lastName"]
        )

        assert customer["fullName"] == expected_name, (
            f"Incorrect name for customer {customer['customerId']}"
        )

        assert customer["email"] == original["email"], (
            f"Incorrect email for customer {customer['customerId']}"
        )

def test_repeatability(customers):
    """TC-012: Verify that the same input consistently produces the same output."""

    response1 = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    response2 = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )


    assert response1.status_code == 200
    assert response2.status_code == 200

    assert response1.json() == [
            {
                "customerId": 101,
                "fullName": "Ana Lee",
                "email": "ana@example.test"
            },
            {
                "customerId": 103,
                "fullName": "Jo Kim",
                "email": "jo@example.test"
            }
        ]

    assert response1.json() == response2.json();