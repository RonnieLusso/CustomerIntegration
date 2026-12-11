
import json
from pathlib import Path

from flask import Flask, jsonify


app = Flask(__name__)

FIXTURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "fixtures/customers.json"
)


@app.route("/customers", methods=["GET"])
def get_customers():
    """Return all customers from the source system."""

    customers = json.loads(
        FIXTURE_PATH.read_text(encoding="utf-8")
    )

    return jsonify(customers), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
