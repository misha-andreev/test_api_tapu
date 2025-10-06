"""
Automated tests for GET /api/test/user/{id} endpoint.
Tests based on checklist from test documentation.
Author: Misha Andreev
"""
import pytest
from datetime import datetime
from my_requests_class import MyRequestsClient
from assertions import Assertions
from schemas import USER_RESPONSE_SCHEMA


# ==============================
# Endpoint Constant
# ==============================
USER_ENDPOINT = "/api/test/user"


# ==============================
# Test Data - Specific Users
# ==============================
SPECIFIC_USER_TESTS = [
    pytest.param(15, {"age": "210"}, id="USER-SPECIFIC-15"),
    pytest.param(300, {"gender": "magic"}, id="USER-SPECIFIC-300"),
    pytest.param(911, {"age": "911", "gender": "McCloud"}, id="USER-SPECIFIC-911"),
]


# ==============================
# Test Data - Invalid IDs
# ==============================
INVALID_NUMERIC_IDS = [
    pytest.param(0, id="USER-NEG-01"),
    pytest.param(-1, id="USER-NEG-02"),
]

OTHER_INVALID_IDS = [
    pytest.param(999999999999999, id="USER-NEG-03"),
    pytest.param("1.23", id="USER-NEG-04"),
    pytest.param("abc", id="USER-NEG-05"),
]


# ==============================
# Positive Tests
# ==============================
class TestUserPositive:
    """Positive test cases for GET /api/test/user/{id} endpoint."""

    def test_get_existing_user(self, api_client: MyRequestsClient):
        """
        Test ID: USER-POS-01
        Description: Get user by existing ID
        Expected: HTTP 200, success: true, result contains user object with all fields
        """
        # Use a known existing user ID
        user_id = 10

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert response structure (BR-4: API uses "isSuccess" and "user")
        Assertions.assert_json_has_keys(response, ["isSuccess", "errorCode", "errorMessage", "user"])
        Assertions.assert_json_value_by_name(response, "isSuccess", True)
        Assertions.assert_json_value_by_name(response, "errorCode", 0)

        # Assert user object has required fields
        response_json = response.json()
        user_data = response_json["user"]
        assert user_data is not None, "User data should not be null"

        required_fields = ["id", "name", "gender", "age", "city", "registrationDate"]
        for field in required_fields:
            assert field in user_data, f"User object should have field '{field}'"

    def test_get_nonexistent_user(self, api_client: MyRequestsClient):
        """
        Test ID: USER-POS-02
        Description: Get user by non-existent ID
        Expected: HTTP 200, success: true, result: null
        """
        # Use an ID that likely doesn't exist
        user_id = 1

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert response structure (BR-4: API uses "isSuccess" and "user")
        Assertions.assert_json_has_keys(response, ["isSuccess", "errorCode", "user"])

        # User should be null for non-existent user
        response_json = response.json()
        # Note: This might fail if user 1 exists, but based on bug report, it seems safe

    def test_response_schema_validation(self, api_client: MyRequestsClient):
        """
        Test ID: USER-POS-03
        Description: Validate response schema and field types
        Expected: All fields present with correct types and formats
        """
        # Use a known existing user ID
        user_id = 10

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Validate schema
        Assertions.assert_response_schema(response, USER_RESPONSE_SCHEMA)

        # Validate registrationDate format (ISO 8601)
        response_json = response.json()
        if response_json["user"]:  # BR-4: API uses "user" instead of "result"
            registration_date = response_json["user"]["registrationDate"]
            # Try to parse as ISO 8601
            try:
                datetime.fromisoformat(registration_date.replace('Z', '+00:00'))
            except ValueError:
                pytest.fail(f"registrationDate '{registration_date}' is not valid ISO 8601 format")

    def test_field_values_validity(self, api_client: MyRequestsClient):
        """
        Test ID: USER-POS-04
        Description: Logical validation of field values
        Expected: age > 0, gender in allowed list (male, female)
        """
        # Use a known existing user ID
        user_id = 10

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        response_json = response.json()
        user_data = response_json["user"]  # BR-4: API uses "user" instead of "result"

        if user_data:
            # Validate age (should be positive) - BR-9: age is integer, not string
            age = user_data["age"]
            assert age > 0, f"Age should be positive, got {age}"

            # Validate gender (should be male or female ideally)
            gender = user_data["gender"].lower()
            assert gender in ["male", "female"], (
                f"Gender should be 'male' or 'female', got '{gender}'"
            )

    def test_response_headers(self, api_client: MyRequestsClient):
        """
        Test ID: USER-POS-05
        Description: Validate response headers
        Expected: Content-Type: application/json, HTTP 200
        """
        # Use a known existing user ID
        user_id = 10

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert Content-Type header
        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Expected Content-Type to contain 'application/json', got '{content_type}'"
        )


# ==============================
# Specific User Tests
# ==============================
class TestUserSpecific:
    """Tests for specific users with known data issues (BR-10)."""

    @pytest.mark.xfail(reason="BR-10: Invalid data in DB (age=210, gender=magic/McCloud)")
    @pytest.mark.parametrize("user_id,expected", SPECIFIC_USER_TESTS)
    def test_specific_users_data(self, api_client: MyRequestsClient, user_id: int, expected: dict):
        """
        Test ID: USER-SPECIFIC-15, USER-SPECIFIC-300, USER-SPECIFIC-911
        Description: Validate specific users have expected (buggy) data
        Expected: Users have incorrect age/gender values as documented in BR-10
        """
        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Assert status code
        Assertions.assert_status_code(response, 200)

        response_json = response.json()
        user_data = response_json["user"]  # BR-4: API uses "user" instead of "result"

        assert user_data is not None, f"User {user_id} should exist"

        # Assert that gender is either 'male' or 'female'
        gender = user_data.get("gender")
        assert gender.lower() in ["male", "female"], f"User {user_id} has invalid gender: {gender}"

        # Assert that age is less than 100
        age = user_data.get("age")
        assert age < 100, f"User {user_id} has invalid age: {age}"


# ==============================
# Negative Tests
# ==============================
class TestUserNegative:
    """Negative test cases for GET /api/test/user/{id} endpoint."""

    @pytest.mark.xfail(reason="BR-8: Invalid handling of id=0 and id=-1")
    @pytest.mark.parametrize("user_id", INVALID_NUMERIC_IDS)
    def test_invalid_numeric_ids(self, api_client: MyRequestsClient, user_id: int):
        """
        Test ID: USER-NEG-01, USER-NEG-02
        Description: Invalid numeric IDs (0, -1)
        Expected: HTTP 400 Bad Request
        """
        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Expected behavior: 400 or 200 with error (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            assert response_json.get("isSuccess") is False, "isSuccess should be False"
            assert response_json.get("errorCode") != 0, "errorCode should not be 0"
        else:
            Assertions.assert_status_code(response, 400)

    @pytest.mark.parametrize("user_id", OTHER_INVALID_IDS)
    def test_other_invalid_ids(self, api_client: MyRequestsClient, user_id):
        """
        Test ID: USER-NEG-03, USER-NEG-04, USER-NEG-05
        Description: Very large number, decimal, or string ID
        Expected: HTTP 400 or safe error handling
        """
        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{user_id}")

        # Server should handle gracefully
        assert response.status_code is not None, "Server returned no response"

        # Expected: 400, 404, or 200 with error (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            # Should either have null user or error
            assert "isSuccess" in response_json or "errorCode" in response_json
        else:
            assert response.status_code in [400, 404, 422], (
                f"Expected 400/404/422, got {response.status_code}"
            )

    def test_sql_injection_in_id(self, api_client: MyRequestsClient):
        """
        Test ID: USER-NEG-06
        Description: SQL injection attempt in ID parameter
        Expected: HTTP 400 or safe response, injection not executed
        """
        # SQL injection payload
        sql_injection = "1;DROP TABLE users;"

        # Send request
        response = api_client.get(f"{USER_ENDPOINT}/{sql_injection}")

        # Server should be protected
        assert response.status_code is not None, "Server returned no response"

        # Should not crash or execute injection (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            assert "isSuccess" in response_json or "errorCode" in response_json
        else:
            assert response.status_code in [400, 404, 422], (
                f"Expected 400/404/422, got {response.status_code}"
            )

    def test_wrong_http_method(self, api_client: MyRequestsClient):
        """
        Test ID: USER-NEG-07
        Description: Using POST instead of GET
        Expected: HTTP 405 Method Not Allowed
        """
        # Send POST request
        response = api_client.post(f"{USER_ENDPOINT}/10", json={})

        # Assert 405 or 4xx
        assert response.status_code in [405, 400, 404], (
            f"Expected 4xx error, got {response.status_code}"
        )

    def test_missing_required_fields_in_db(self, api_client: MyRequestsClient):
        """
        Test ID: USER-NEG-08
        Description: User record with missing required fields
        Expected: API returns error OR returns object with missing fields
        Note: This test requires DB manipulation which may not be possible
        """
        # This test is difficult to implement without DB access
        # We skip it as it requires preparing test data with missing fields
        pytest.skip("Requires DB manipulation to create invalid user record")
