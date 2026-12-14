
# Customer Integration - Defect Log

## Defect Summary

| Defect ID | Description | Severity | Test Case | Status |
|-----------|-------------|----------|-----------|--------|
| DEF-001 | Missing Customer ID | Medium | TC-004 | Open |
| DEF-002 | Invalid Customer ID Data Type | Medium | TC-005 | Open |
| DEF-003 | Missing Active Flag | Medium | TC-006 | Open |
| DEF-004 | Duplicate Customer IDs | Medium | TC-007 | Open |
| DEF-005 | Improper Malformed JSON Handling | Medium | TC-008 | Open |
| DEF-006 | Incorrect JSON Payload Structure | Medium | TC-009 | Open |

## Testing Baseline

Verification date: 2026-12-11

Testing framework: Python / pytest

Application: CustomerIntegration

Endpoint: POST http://localhost:8081/customers

Total tests: 12
Passed: 6
Failed: 6
Execution time: 27.09 seconds

Open defects: 6
Resolved defects: 0
Closed defects: 0

---

## DEF-XXX - Defect Template

Status: Pending verification
Severity:
Test Case:
Date identified:
Date resolved:
Date closed:

Description:
...

Requirement:
...

Steps to reproduce:
1.
2.
3.

Expected:
...

Actual:
...

Verification evidence:
...

Suspected root cause:
...

Resolution:
Pending.

Regression test:
...

Retest result:
Pending.

---

## DEF-001 - Missing Customer ID

Status: Open
Severity: Medium
Test Case: TC-004
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API accepts an active customer without a required
customer ID.

Requirement:
Every customer must contain a valid customer ID.

Steps to reproduce:
1. Prepare a valid JSON array of customer records.
2. Remove the id field from an active customer.
3. Send a POST request to /customers.

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 200 - OK.

The API reports successful processing despite a
required customer ID being missing.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 200
Test result: FAILED

Suspected root cause:
Missing required field validation before data
transformation.

Resolution:
Pending.

Regression test:
test_missing_customer_id

Retest result:
Pending.

---

## DEF-002 - Invalid Customer ID Data Type

Status: Open
Severity: Medium
Test Case: TC-005
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API accepts customer IDs that are not integers.

Requirement:
Customer IDs must be integers.

Steps to reproduce:
1. Prepare a valid JSON array of customer records.
2. Set an active customer's id field to "abc".
3. Send a POST request to /customers.

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 200 - OK.

The API reports successful processing despite an
invalid customer ID data type.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 200
Test result: FAILED

Suspected root cause:
Missing customer ID data type validation before
data transformation.

Resolution:
Pending.

Regression test:
test_invalid_customer_id_data_type

Retest result:
Pending.

---

## DEF-003 - Missing Active Flag

Status: Open
Severity: Medium
Test Case: TC-006
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API accepts customer records that are missing
the required active field.

Requirement:
Every customer must contain an active field
indicating whether the customer is active or inactive.

Steps to reproduce:
1. Prepare a valid JSON array of customer records.
2. Remove the active field from a customer.
3. Send a POST request to /customers.

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 200 - OK.

The API reports successful processing despite the
required active field being missing.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 200
Test result: FAILED

Suspected root cause:
Missing required field validation before filtering
customer records.

Resolution:
Pending.

Regression test:
test_missing_active_flag

Retest result:
Pending.

---

## DEF-004 - Duplicate Customer IDs

Status: Open
Severity: Medium
Test Case: TC-007
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API accepts multiple active customers with
identical customer IDs.

Requirement:
Customer IDs must be unique within the incoming
customer array.

Steps to reproduce:
1. Prepare a valid JSON array of customer records.
2. Assign the same customer ID to multiple customers,
   including at least two active customers.
3. Send a POST request to /customers.

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 200 - OK.

The API reports successful processing despite
duplicate customer IDs being present.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 200
Test result: FAILED

Suspected root cause:
Missing duplicate customer ID validation before
data transformation.

Resolution:
Pending.

Regression test:
test_duplicate_customer_ids

Retest result:
Pending.

---

## DEF-005 - Improper Malformed JSON Handling

Status: Open
Severity: Medium
Test Case: TC-008
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API returns an internal server error instead
of a client error when malformed JSON is submitted.

Requirement:
The API must reject syntactically invalid JSON
with an appropriate client error response.

Steps to reproduce:
1. Prepare a malformed JSON payload by removing
   the closing square bracket from a JSON array.
2. Set the Content-Type header to application/json.
3. Send the raw payload in a POST request to
   /customers.

Example malformed payload:

    [{"id": 101}

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 500 - Internal Server Error.

The API returns a server error instead of indicating
that the client submitted invalid JSON.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 500
Test result: FAILED

Suspected root cause:
Missing or insufficient JSON parsing error handling.

The specific MuleSoft error type must be confirmed
through application logs.

Resolution:
Pending.

Regression test:
test_malformed_json

Retest result:
Pending.

---

## DEF-006 - Incorrect JSON Payload Structure

Status: Open
Severity: Medium
Test Case: TC-009
Date identified: 2026-12-11
Date resolved: Pending
Date closed: Pending

Description:
The API returns an internal server error when
a single JSON object is submitted instead of
an array of customer records.

Requirement:
The incoming JSON payload must be an array of
customer records.

Steps to reproduce:
1. Prepare a valid individual customer JSON object.
2. Do not wrap the customer object in a JSON array.
3. Send a POST request to /customers.

Expected:
HTTP 400 - Bad Request.

Actual:
HTTP 500 - Internal Server Error.

The API returns a server error instead of indicating
that the client submitted an unsupported payload
structure.

Verification evidence:
Confirmed through automated pytest execution.

Expected status code: 400
Actual status code: 500
Test result: FAILED

Suspected root cause:
Missing payload structure validation before the
DataWeave transformation.

The specific MuleSoft error type must be confirmed
through application logs.

Resolution:
Pending.

Regression test:
test_invalid_payload_structure

Retest result:
Pending.

## DEF-007 - Source System Unavailability Handling

Status: Open
Severity: Medium
Test Case: TC-019

Description:
The integration does not appropriately handle
an unavailable upstream source system.

Expected:
HTTP 503 - Service Unavailable.

Actual:
[Record observed behavior]

Root cause:
Pending investigation.

Resolution:
Pending.

Regression test:
Pending implementation.

Retest result:
Pending.