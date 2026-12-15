# Customer Integration — Defect Log

**Last updated:** December 15, 2026  
**Milestone:** Step 5 — Data Validation and Error Handling  
**Component:** MuleSoft `processCustomersFlow` / `POST /customers`

## Summary

All six original customer API validation defects have been resolved and their existing automated retests passed. The six previously passing tests also passed in the latest regression run.

| Defect ID | Description                   | Severity | Original HTTP status | Expected HTTP status | Status   |
|-----------|-------------------------------|----------|---------------------:|---------------------:|----------|
| DEF-001   | Missing customer ID           | Medium   |                  200 |                  400 | Resolved |
| DEF-002   | Invalid customer ID data type | Medium   |                  200 |                  400 | Resolved |
| DEF-003   | Missing active flag           | Medium   |                  200 |                  400 | Resolved |
| DEF-004   | Duplicate customer IDs        | Medium   |                  200 |                  400 | Resolved |
| DEF-005   | Malformed JSON                | Medium   |                  500 |                  400 | Resolved |
| DEF-006   | Invalid payload structure     | Medium   |                  500 |                  400 | Resolved |

Status “Resolved” means the original automated defect retest passed. This does not imply that every possible invalid input or upstream failure has been tested.

## Test evidence

**Test suite:** `tests/test_api.py`  
**Test environment:** Local MuleSoft application, Windows, Python 3.12.10, pytest 9.2.0  
**Endpoint:** `http://localhost:8081/customers`  
**Method:** POST

| Test run                                  | Passed | Failed | Pass rate | Duration |
|-------------------------------------------|-------:|-------:|----------:|---------:|
| Reproduced baseline — 2026-12-15          |      6 |      6 |       50% |  27.48 s |
| Schema validation regression — 2026-12-15 |     10 |      2 |     83.3% |  27.43 s |
| Final direct API regression — 2026-12-15  |     12 |      0 |      100% |  27.15 s |

``` bash
python -m pytest -v tests/test_api.py
```

Final observed result:

``` text
============================= 12 passed in 27.15s =============================
```

## Detailed defect records

### DEF-001 — Missing Customer ID

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-004 — `test_missing_customer_id`  
**Retest date:** 2026-12-15

**Description:** The API accepted a customer record without its required `id` field.

**Steps to reproduce:**

1.  Load the valid customer fixture.
2.  Remove `id` from the first customer (`del customers[0]["id"]`).
3.  Submit the modified array to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 200 OK.

**Root cause:** The original transformation did not validate required customer IDs before processing the records.

**Resolution:** Added schema validation in `validateCustomersSubflow`. A missing or null ID fails the numeric type check and raises `APP:INVALID_CUSTOMERS`. The flow-level error handler maps this error to HTTP 400.

**Retest result:** PASS — HTTP 400 assertion satisfied.

### DEF-002 — Invalid Customer ID Data Type

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-005 — `test_invalid_customer_id_data_type`  
**Retest date:** 2026-12-15

**Description:** The API accepted a string value for a customer ID that must be an integer.

**Steps to reproduce:**

1.  Load the valid customer fixture.
2.  Set `customers[0]["id"] = "abc"`.
3.  Submit the modified array to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 200 OK.

**Root cause:** The original transformation mapped customer IDs without enforcing their data type.

**Resolution:** Added a numeric type check followed by a whole-number check using `mod(customer.id, 1) == 0`. Invalid records raise `APP:INVALID_CUSTOMERS` and are rejected with HTTP 400.

**Retest result:** PASS — HTTP 400 assertion satisfied for the string ID. Additional invalid ID types and fractional values still require dedicated test cases.

### DEF-003 — Missing Active Flag

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-006 — `test_missing_active_flag`  
**Retest date:** 2026-12-15

**Description:** The API accepted a customer record without the required `active` flag.

**Steps to reproduce:**

1.  Load the valid customer fixture.
2.  Remove `active` from the first customer (`del customers[0]["active"]`).
3.  Submit the modified array to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 200 OK.

**Root cause:** Filtering on the active flag did not enforce the presence or Boolean type of the field. Invalid records could be silently excluded instead of rejected.

**Resolution:** Added `customer.active is Boolean` to schema validation before filtering. Missing, null, or non-Boolean values fail validation and raise `APP:INVALID_CUSTOMERS`.

**Retest result:** PASS — HTTP 400 assertion satisfied for the missing flag.

### DEF-004 — Duplicate Customer IDs

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-007 — `test_duplicate_customer_ids`  
**Retest date:** 2026-12-15

**Description:** The API accepted multiple active customer records with the same ID.

**Steps to reproduce:**

1.  Load the valid customer fixture.
2.  Assign the first customer’s ID to the third customer (`customers[2]["id"] = customers[0]["id"]`).
3.  Submit the modified array to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 200 OK.

**Root cause:** The original flow had no business rule enforcing customer ID uniqueness.

**Resolution:** Added a Choice branch that compares the original array size with the size after applying `distinctBy` to customer IDs:

``` dataweave
sizeOf(payload) != sizeOf(payload distinctBy ((customer) -> customer.id))
```

If the sizes differ, the flow raises `APP:INVALID_CUSTOMERS` and returns HTTP 400. The implemented rule applies to all incoming customers, including inactive records, before filtering.

**Retest result:** PASS — HTTP 400 assertion satisfied for duplicate active IDs. Duplicate IDs involving inactive records still require explicit test coverage.

### DEF-005 — Malformed JSON

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-008 — `test_malformed_json`  
**Retest date:** 2026-12-15

**Description:** Malformed JSON caused an uncontrolled server error instead of a client validation error.

**Steps to reproduce:**

1.  Construct the raw request body `'[{"id": 101}'`, intentionally omitting the closing square bracket.
2.  Submit the body using `Content-Type: application/json` to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 500 Internal Server Error.

**Root cause:** DataWeave attempted to parse malformed JSON while evaluating the payload structure. The reproduced Mule console log identified `MULE:EXPRESSION` in the Choice Router while evaluating `not (payload is Array)`, with the message `Unexpected end-of-input ... expected ']'`.

**Resolution:** Introduced a dedicated JSON parsing step in a Try scope before the Choice Router. The scoped On Error Continue handler captures parsing expression failures using `jsonParsingFailed`. A first-priority Choice branch raises `APP:INVALID_CUSTOMERS` when parsing fails, allowing the existing flow-level error handler to return HTTP 400. This avoids globally treating every expression error as invalid client input.

**Retest result:** PASS — HTTP 400 assertion satisfied for the malformed JSON test.

### DEF-006 — Invalid Payload Structure

**Status:** Resolved — Retest Passed  
**Severity:** Medium  
**Test case:** TC-009 — `test_invalid_payload_structure`  
**Retest date:** 2026-12-15

**Description:** Submitting a single JSON object instead of an array caused an uncontrolled server error.

**Steps to reproduce:**

1.  Load the valid customer fixture.
2.  Select the first customer object (`invalid_payload = customers[0]`).
3.  Submit that object, rather than an array, to `POST /customers`.

**Expected result:** HTTP 400 Bad Request.

**Original actual result:** HTTP 500 Internal Server Error.

**Root cause:** The original transformation assumed an array input and attempted array operations without validating the payload structure.

**Resolution:** Added an array structure check in `validateCustomersSubflow` using `not (payload is Array)`. Invalid structures raise `APP:INVALID_CUSTOMERS` with the description `Expected a JSON array of customers.` Configured On Error Propagate to set the HTTP status and generate a JSON error payload. Configured the HTTP Listener to use `vars.httpStatus default 500` and the error payload in its error response.

**Retest result:** PASS — HTTP 400 assertion satisfied. The isolated normal-input regression test also passed.

## Shared implementation changes

- Added `validateCustomersSubflow` and invoked it through Flow Reference from `processCustomersFlow` before filtering and mapping.
- Added syntax, array structure, customer schema, and unique ID validation.
- Enforced numeric whole-number IDs, string names and email, and Boolean active flags.
- Reused the custom `APP:INVALID_CUSTOMERS` error type for validation failures.
- Configured On Error Propagate, HTTP status and error description variables, and a standardized JSON error payload.
- Configured the HTTP Listener’s dynamic error status and body. Corrected a nested expression delimiter issue encountered during development.

The intended validation error body contains an `error` field with value `INVALID_CUSTOMERS` and a `message` field describing the failure. The existing negative Python tests verify HTTP status; independent assertions for the response body and media type are still needed.

## Final regression results

| Test case | Test function                        | Result |
|-----------|--------------------------------------|--------|
| TC-001    | `test_normal`                        | PASS   |
| TC-002    | `test_all_customers_inactive`        | PASS   |
| TC-003    | `test_empty_customer_array`          | PASS   |
| TC-004    | `test_missing_customer_id`           | PASS   |
| TC-005    | `test_invalid_customer_id_data_type` | PASS   |
| TC-006    | `test_missing_active_flag`           | PASS   |
| TC-007    | `test_duplicate_customer_ids`        | PASS   |
| TC-008    | `test_malformed_json`                | PASS   |
| TC-009    | `test_invalid_payload_structure`     | PASS   |
| TC-010    | `test_special_characters`            | PASS   |
| TC-011    | `test_large_payload`                 | PASS   |
| TC-012    | `test_repeatability`                 | PASS   |

**Conclusion:** All six original defect retests passed, and all six previously passing tests remained successful. No regressions were detected within this 12-test suite.

## Outstanding work and verification

The current results apply only to the direct customer API. Step 5 is not yet complete.

- Apply the reusable validation subflow to `syncCustomersFlow` and verify upstream data validation.
- Implement and verify controlled upstream error responses: HTTP 502 for invalid upstream data, HTTP 503 for source unavailability, and HTTP 504 for upstream timeout, according to the proposed project contract.
- Retest TC-019 (`test_source_unavailable`) with the source API deliberately stopped. Its final HTTP status has not yet been verified.
- Expand Python tests with parameterized invalid field values, inactive-record validation, and JSON error response assertions.
- Rerun the existing MUnit suite and add validation and error-handling tests.
- Generate updated JUnit XML and MUnit coverage reports.

Suggested commands for the next verification run:

``` bash
python -m pytest -v tests/test_api.py --junitxml=test-results/customer-validation.xml
mvn clean test
```

The report-generation command and MUnit rerun are pending verification. This document records the supplied console results, not a newly executed test run.
