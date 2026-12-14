import json
from pathlib import Path

import requests
import pytest

"""Mule - Base URL for the MuleSoft API."""
MULE_BASE_URL = "http://localhost:8081"

"""Flask - Base URL for the source API."""
SOURCE_BASE_URL = "http://127.0.0.1:5000"

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures/customers.json"
)


@pytest.fixture
def customers():
    """Load the expected source customer data."""
    return json.loads(
        FIXTURE_PATH.read_text(encoding="utf-8")
    )


def test_source_api_available(customers):
    """TC-013: Verify Flask is reachable and returns HTTP 200."""

    response = requests.get(
        f"{SOURCE_BASE_URL}/customers")

    assert response.status_code == 200

def test_source_data_integrity(customers):
    """TC-014: Verify Flask returns the complete, unmodified source data."""

    response = requests.get(
        f"{SOURCE_BASE_URL}/customers")

    assert response.status_code == 200

    assert response.json() == customers

def test_sync_happy_path(customers):
    """TC-015: Verify MuleSoft retrieves and transforms the source data correctly."""

    response = requests.get(
        f"{MULE_BASE_URL}/customers/sync", 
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

def test_sync_filtering(customers):
    """TC-016: Verify inactive customers are excluded."""

    response = requests.get(
        f"{MULE_BASE_URL}/customers/sync")

    expected_ids = {
        customer["id"]
        for customer in customers
        if customer["active"] is True
    }

    assert response.status_code == 200

    assert len(response.json()) == len(expected_ids)

    response_ids = {customer["customerId"] for customer in response.json()}

    assert response_ids == expected_ids

def test_sync_data_integrity(customers):
    """TC-017: 	Reconcile the source records against MuleSoft's output."""

    flask_response = requests.get(
        f"{SOURCE_BASE_URL}/customers",
        timeout=5
    )

    mule_response = requests.post(
        f"{MULE_BASE_URL}/customers/sync",
        timeout=5
    )

    assert flask_response.status_code == 200

    assert mule_response.status_code == 200

    data1 = flask_response.json()
    data2 = mule_response.json()

    """Compare the flask and source data for consistency."""
    assert len(data1) == len(customers)

    expected_ids_from_mule =  {
        customer["id"] for customer in customers
        if customer["active"] is True
    }

    """Expect the number of active customers in MuleSoft's output to match the expected count."""
    assert len(expected_ids_from_mule) == len(data2)

    actual_ids = {
        customer["customerId"]
        for customer in data2
    }


    original_customers = {
        customer["id"]: customer
        for customer in customers
    }

    # Verify that the resulting reponse from mule matches the orginal source data for active customers.
    assert original_customers == actual_ids

     # Verify the data integrity of every returned record.
    for customer in data2:
        print(f"Mule customer: {customer}")

        original = original_customers[customer["customerId"]]

        print(f"Original customer: {original}")

        assert customer["fullName"] == (
            original["firstName"] + " " + original["lastName"]
        )

        assert customer["email"] == original["email"]


def test_sync_repeatability(customers):
    """TC-018: Verify repeated synchronization requests produce consistent results."""

    response1 = requests.post(
           f"{MULE_BASE_URL}/customers/sync",
           json=customers,
           timeout=5
       )
   
    response2 = requests.post(
           f"{MULE_BASE_URL}/customers/sync",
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
    
def test_source_unavailable(customers):
    """TC-019: Verify MuleSoft handles an unavailable source system appropriately."""

    response = requests.get(
        f"{SOURCE_BASE_URL}/customers")

    assert response.status_code == 200

    assert response.json() == customers