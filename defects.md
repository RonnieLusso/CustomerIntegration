# DEF-000 - Defect Outline

Requirement:
...

Steps to reproduce:
1. 
2. 

Expected:
...

Actual:
...

Status:
...

---

## DEF-001 - Missing Customer ID

Status: Pending verification
Severity: Medium
Test Case: TC-004

Description:
The API accepts active customers without a required ID.

Steps to reproduce:
1. Send a POST request to /customers.
2. Remove the ID field from an active customer.

Expected:
HTTP 400 - Bad Request.

Predicted actual:
HTTP 200 with a null customerId in the response.

Root cause:
Missing required field validation.

Resolution:
Pending.

Regression test:
test_missing_customer_id

Retest result:
Pending.

---

## DEF-002 - Invalid Customer ID Data Type

Status: Pending verification
Severity: Medium
Test Case: TC-005

Description:
The API accepts customer IDs that are not integers.

Steps to reproduce:
1. Send a POST request to /customers.
2. Set an active customer's ID to "abc".

Expected:
HTTP 400 - Bad Request.

Predicted actual:
HTTP 200 with an invalid customerId in the response.

Root cause:
Missing data type validation.

Resolution:
Pending.

Regression test:
test_invalid_customer_id_type

Retest result:
Pending.

---

## DEF-003 - Missing Active Flag

Status: Pending verification
Severity: Medium
Test Case: TC-006

Description:
The API silently excludes customers that are missing
the required active field.

Steps to reproduce:
1. Send a POST request to /customers.
2. Remove the active field from a customer.

Expected:
HTTP 400 - Bad Request.

Predicted actual:
HTTP 200 with the customer excluded from the response.

Root cause:
Missing validation before filtering customer records.

Resolution:
Pending.

Regression test:
test_missing_active_flag

Retest result:
Pending.

---

## DEF-004 - Duplicate Customer IDs

Status: Pending verification
Severity: Medium
Test Case: TC-007

Description:
The API accepts multiple active customers with the
same customer ID.

Steps to reproduce:
1. Send a POST request to /customers.
2. Include two active customers with identical IDs.

Expected:
HTTP 400 - Bad Request.

Predicted actual:
HTTP 200 with duplicate customer IDs in the response.

Root cause:
Missing duplicate record validation.

Resolution:
Pending.

Regression test:
test_duplicate_customer_ids

Retest result:
Pending.

---

## DEF-005 - Improper Malformed JSON Handling

Status: Pending verification
Severity: Medium
Test Case: TC-008

Description:
The API may return an internal server error instead
of a client error when malformed JSON is submitted.

Steps to reproduce:
1. Send a POST request to /customers.
2. Remove a closing bracket from the JSON payload.

Expected:
HTTP 400 - Bad Request.

Predicted actual:
Possible HTTP 500 or an unhandled parsing error.

Suspected root cause:
Missing JSON parsing error handling.

Resolution:
Pending.

Regression test:
test_malformed_json

Retest result:
Pending.

---

## DEF-006 - Incorrect JSON Payload Structure

Status: Pending verification
Severity: Medium
Test Case: TC-009

Description:
The API does not explicitly validate that the
incoming JSON payload is an array of customers.

Steps to reproduce:
1. Send a POST request to /customers.
2. Submit a single JSON object instead of an array.

Expected:
HTTP 400 - Bad Request.

Predicted actual:
Possible HTTP 500 caused by a DataWeave type error.

Suspected root cause:
Missing payload structure validation.

Resolution:
Pending.

Regression test:
test_invalid_payload_structure

Retest result:
Pending.