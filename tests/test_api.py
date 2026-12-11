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