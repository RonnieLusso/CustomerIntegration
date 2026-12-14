
import json
from pathlib import Path

import requests
import pytest


BASE_URL = "http://localhost:8081"
FLASK_URL = "http://127.0.0.1:5000"

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures/customers.json"
)


@pytest.fixture
def customers():
    """Load a fresh copy of the customer data for each test."""
    return json.loads(
        FIXTURE_PATH.read_text(encoding="utf-8")
    )


def test_normal(customers):
    """TC-001: Verify normal processing of valid customer data."""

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
    """TC-002: Verify that all inactive customers are filtered out."""

    for customer in customers:
        customer["active"] = False

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200
    assert response.json() == []


def test_empty_customer_array():
    """TC-003: Verify that an empty customer array is handled correctly."""

    customers = []

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200
    assert response.json() == []


def test_missing_customer_id(customers):
    """
    TC-004: Verify that required customer IDs are enforced.
    DEF-001: Customer ID is a required field.
    """

    del customers[0]["id"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400


def test_invalid_customer_id_data_type(customers):
    """
    TC-005: Verify that customer IDs must be integers.
    DEF-002: Customer ID must be an integer.
    """

    customers[0]["id"] = "abc"

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400


def test_missing_active_flag(customers):
    """
    TC-006: Verify that the active flag is required.
    DEF-003: Active flag is a required field.
    """

    del customers[0]["active"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400


def test_duplicate_customer_ids(customers):
    """
    TC-007: Verify that duplicate active customer IDs are not allowed.
    DEF-004: Active customer IDs must be unique.
    """

    # Assign the same ID to two active customers.
    customers[2]["id"] = customers[0]["id"]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 400


def test_malformed_json():
    """
    TC-008: Verify that malformed JSON is handled correctly.
    DEF-005: JSON must be well-formed.
    """

    # Intentionally omit the closing square bracket.
    malformed_json = '[{"id": 101}'

    response = requests.post(
        f"{BASE_URL}/customers",
        data=malformed_json,
        headers={"Content-Type": "application/json"},
        timeout=5
    )

    assert response.status_code == 400


def test_invalid_payload_structure(customers):
    """
    TC-009: Verify that the API enforces the expected payload structure.
    DEF-006: Incorrect JSON payload structure.
    """

    # Submit a single JSON object instead of an array.
    invalid_payload = customers[0]

    response = requests.post(
        f"{BASE_URL}/customers",
        json=invalid_payload,
        timeout=5
    )

    assert response.status_code == 400


def test_special_characters(customers):
    """TC-010: Verify that international characters are preserved."""

    customers[0]["firstName"] = "José"
    customers[0]["lastName"] = "García"

    response = requests.post(
        f"{BASE_URL}/customers",
        json=customers,
        timeout=5
    )

    assert response.status_code == 200

    assert response.json() == [
        {
            "customerId": 101,
            "fullName": "José García",
            "email": "ana@example.test"
        },
        {
            "customerId": 103,
            "fullName": "Jo Kim",
            "email": "jo@example.test"
        }
    ]


def test_large_payload():
    """
    TC-011: Verify that a large batch of customers can be processed
    without losing, duplicating, or corrupting records.
    """

    # Generate 1,000 unique active customers.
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

    # Verify successful request processing.
    assert response.status_code == 200

    data = response.json()

    # Verify that the response is an array.
    assert isinstance(data, list)

    # Verify that no records were lost or unexpectedly added.
    assert len(data) == len(customers), (
        f"Expected {len(customers)} records, received {len(data)}"
    )

    # Verify that all expected customer IDs are present.
    expected_ids = {customer["id"] for customer in customers}
    actual_ids = {customer["customerId"] for customer in data}

    assert actual_ids == expected_ids, (
        "Returned customer IDs do not match the input customer IDs"
    )

    # Verify that no duplicate customer IDs exist.
    assert len(actual_ids) == len(data), (
        "Duplicate customer IDs found"
    )

    # Create a lookup dictionary using the original customer IDs.
    original_customers = {
        customer["id"]: customer
        for customer in customers
    }

    # Verify the data integrity of every returned record.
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
    """TC-012: Verify that identical inputs produce identical outputs."""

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

    # Verify that both requests succeeded.
    assert response1.status_code == 200
    assert response2.status_code == 200

    # Verify that the first response contains the expected data.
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

    # Verify that both responses are identical.
    assert response1.json() == response2.json(), (
        "Identical requests produced different responses"
    )

