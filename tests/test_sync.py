
import json
from pathlib import Path

import requests
import pytest


# Base URL for the MuleSoft API.
MULE_BASE_URL = "http://localhost:8081"

# Base URL for the Flask source API.
SOURCE_BASE_URL = "http://127.0.0.1:5000"

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures/customers.json"
)

# Expected transformed response from MuleSoft.
EXPECTED_SYNC_RESPONSE = [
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


@pytest.fixture
def customers():
    """Load the expected source customer data."""
    return json.loads(
        FIXTURE_PATH.read_text(encoding="utf-8")
    )


def test_source_api_available():
    """TC-013: Verify Flask is reachable and returns HTTP 200."""

    response = requests.get(
        f"{SOURCE_BASE_URL}/customers",
        timeout=5
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_source_data_integrity(customers):
    """TC-014: Verify Flask returns the complete, unmodified source data."""

    response = requests.get(
        f"{SOURCE_BASE_URL}/customers",
        timeout=5
    )

    assert response.status_code == 200
    assert response.json() == customers


def test_sync_happy_path():
    """TC-015: Verify MuleSoft retrieves and transforms the source data correctly."""

    response = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    assert response.status_code == 200
    assert response.json() == EXPECTED_SYNC_RESPONSE


def test_sync_filtering(customers):
    """TC-016: Verify inactive customers are excluded."""

    response = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

    # Determine which customers should be returned.
    expected_ids = {
        customer["id"]
        for customer in customers
        if customer["active"] is True
    }

    # Retrieve the IDs actually returned by MuleSoft.
    response_ids = {
        customer["customerId"]
        for customer in data
    }

    # Verify the correct customers were returned.
    assert response_ids == expected_ids

    # Verify no duplicate customer IDs were returned.
    assert len(response_ids) == len(data)


def test_sync_data_integrity(customers):
    """TC-017: Reconcile the source records against MuleSoft's output."""

    flask_response = requests.get(
        f"{SOURCE_BASE_URL}/customers",
        timeout=5
    )

    mule_response = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    # Verify both requests succeeded.
    assert flask_response.status_code == 200
    assert mule_response.status_code == 200

    data1 = flask_response.json()
    data2 = mule_response.json()

    assert isinstance(data1, list)
    assert isinstance(data2, list)

    # Verify Flask returned the expected source data.
    assert data1 == customers

    # Determine the expected active customer IDs
    # from the actual Flask response.
    expected_ids_from_mule = {
        customer["id"]
        for customer in data1
        if customer["active"] is True
    }

    # Retrieve the actual customer IDs from MuleSoft.
    actual_ids = {
        customer["customerId"]
        for customer in data2
    }

    # Verify the correct customers were returned.
    assert expected_ids_from_mule == actual_ids

    # Verify no duplicate customer IDs were returned.
    assert len(actual_ids) == len(data2)

    # Create a lookup dictionary from the Flask response.
    original_customers = {
        customer["id"]: customer
        for customer in data1
    }

    # Verify the data integrity of every returned record.
    for customer in data2:
        original = original_customers[customer["customerId"]]

        assert customer["fullName"] == (
            original["firstName"] + " " + original["lastName"]
        ), f"Name mismatch for customer {customer['customerId']}"

        assert customer["email"] == original["email"], (
            f"Email mismatch for customer {customer['customerId']}"
        )


def test_sync_repeatability():
    """TC-018: Verify repeated synchronization requests produce consistent results."""

    response1 = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    response2 = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    # Verify both requests succeeded.
    assert response1.status_code == 200
    assert response2.status_code == 200

    data1 = response1.json()
    data2 = response2.json()

    # Verify the first response contains the expected data.
    assert data1 == EXPECTED_SYNC_RESPONSE

    # Verify both responses are identical.
    assert data1 == data2, (
        "Identical requests produced different responses"
    )


@pytest.mark.skip(reason="Requires Flask to be stopped manually")
def test_source_unavailable():
    """TC-019: Verify handling of an unavailable source system."""

    response = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    assert response.status_code == 503
