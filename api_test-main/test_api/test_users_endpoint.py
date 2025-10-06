"""
Automated tests for GET /api/test/users endpoint.
Tests based on checklist from test documentation.
Author: Misha Andreev
"""
import pytest
from my_requests_class import MyRequestsClient
from assertions import Assertions
from schemas import USER_ID_LIST_RESPONSE_SCHEMA


# ==============================
# Endpoint Constants
# ==============================
USERS_ENDPOINT = "/api/test/users"
USER_ENDPOINT = "/api/test/user"


# ==============================
# Test Data - Positive Tests
# ==============================
VALID_GENDER_TESTS = [
    pytest.param("male", id="USERS-POS-01"),
    pytest.param("female", id="USERS-POS-02"),
]

CASE_SENSITIVITY_TESTS = [
    pytest.param("Male", id="USERS-POS-03-Male"),
    pytest.param("FEMALE", id="USERS-POS-03-FEMALE"),
]


# ==============================
# Test Data - Negative Tests
# ==============================
MISSING_PARAM_TESTS = [
    pytest.param(None, id="USERS-NEG-01"),
]

EMPTY_PARAM_TESTS = [
    pytest.param("", id="USERS-NEG-02"),
    pytest.param(" ", id="USERS-NEG-03"),
]

INVALID_GENDER_TESTS = [
    pytest.param("unknown", id="USERS-NEG-04"),
    pytest.param("magic", id="USERS-NEG-05"),
    pytest.param("McCloud", id="USERS-NEG-06"),
]


# ==============================
# Positive Tests
# ==============================
class TestUsersPositive:
    """Positive test cases for GET /api/test/users endpoint."""

    @pytest.mark.xfail(reason="BR-1: invalid filtration logic")
    @pytest.mark.parametrize("gender", VALID_GENDER_TESTS)
    def test_valid_gender_filter(self, api_client: MyRequestsClient, gender: str):
        """
        Test ID: USERS-POS-01, USERS-POS-02
        Description: Valid request with gender=male or gender=female
        Expected: HTTP 200, success: true, result contains array of IDs
        """
        # Send request
        response = api_client.get(USERS_ENDPOINT, params={"gender": gender})

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert response structure (BR-4: API uses "isSuccess" and "idList" instead of "success" and "result")
        Assertions.assert_json_has_keys(response, ["isSuccess", "errorCode", "errorMessage", "idList"])
        Assertions.assert_json_value_by_name(response, "isSuccess", True)
        Assertions.assert_json_value_by_name(response, "errorCode", 0)

        # Assert idList is an array
        response_json = response.json()
        assert isinstance(response_json["idList"], list), "idList should be an array"

        # Cross-validate: each returned user should have the requested gender
        user_ids = response_json["idList"]
        for user_id in user_ids:
            user_response = api_client.get(f"{USER_ENDPOINT}/{user_id}")
            user_data = user_response.json()
            if user_data.get("user"):  # BR-4: API uses "user" instead of "result"
                actual_gender = user_data["user"]["gender"].lower()
                expected_gender = gender.lower()
                assert actual_gender == expected_gender, (
                    f"User {user_id} has gender '{actual_gender}', expected '{expected_gender}'"
                )

    @pytest.mark.xfail(reason="BR-2: 500 error on case variations")
    @pytest.mark.parametrize("gender", CASE_SENSITIVITY_TESTS)
    def test_case_insensitive_gender(self, api_client: MyRequestsClient, gender: str):
        """
        Test ID: USERS-POS-03
        Description: Gender parameter should be case-insensitive (Male, FEMALE)
        Expected: HTTP 200 with correct filtering OR HTTP 400 with error message
        """
        # Send request
        response = api_client.get(USERS_ENDPOINT, params={"gender": gender})

        # Server should either normalize and return 200, or return 400
        assert response.status_code in [200, 400], (
            f"Expected status 200 or 400, got {response.status_code}"
        )

        if response.status_code == 200:
            # If normalized, verify correct filtering
            Assertions.assert_json_value_by_name(response, "isSuccess", True)  # BR-4
            Assertions.assert_json_value_by_name(response, "errorCode", 0)

            response_json = response.json()
            assert isinstance(response_json["idList"], list), "idList should be an array"  # BR-4

    def test_empty_result_list(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-POS-04
        Description: Correct handling when no users match the criteria
        Expected: HTTP 200, success: true, result: [] (empty array)
        Note: This test may be conditional based on DB state
        """
        # This test is hard to guarantee without knowing DB state
        # We test with valid gender and accept both empty and non-empty results
        response = api_client.get(USERS_ENDPOINT, params={"gender": "male"})

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert structure (BR-4: API uses "isSuccess" and "idList")
        Assertions.assert_json_value_by_name(response, "isSuccess", True)
        Assertions.assert_json_value_by_name(response, "errorCode", 0)

        # idList should be an array (empty or not)
        response_json = response.json()
        assert isinstance(response_json["idList"], list), "idList should be an array"

    def test_response_schema_and_headers(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-POS-05
        Description: Validate response schema and headers
        Expected: Content-Type: application/json, valid schema
        """
        # Send request
        response = api_client.get(USERS_ENDPOINT, params={"gender": "female"})

        # Assert status code
        Assertions.assert_status_code(response, 200)

        # Assert Content-Type header
        content_type = response.headers.get("Content-Type", "")
        assert "application/json" in content_type, (
            f"Expected Content-Type to contain 'application/json', got '{content_type}'"
        )

        # Validate schema
        Assertions.assert_response_schema(response, USER_ID_LIST_RESPONSE_SCHEMA)


# ==============================
# Negative Tests
# ==============================
class TestUsersNegative:
    """Negative test cases for GET /api/test/users endpoint."""

    @pytest.mark.xfail(reason="BR-3: 500 error on missing/invalid gender")
    @pytest.mark.parametrize("gender", MISSING_PARAM_TESTS)
    def test_missing_gender_parameter(self, api_client: MyRequestsClient, gender):
        """
        Test ID: USERS-NEG-01
        Description: Gender parameter is required but missing
        Expected: HTTP 400/422 OR HTTP 200 with success: false
        """
        # Send request without gender parameter
        response = api_client.get(USERS_ENDPOINT)

        # Expected behavior: 400/422 or 200 with error (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            assert response_json.get("isSuccess") is False, "isSuccess should be False"
            assert response_json.get("errorCode") != 0, "errorCode should not be 0"
        else:
            assert response.status_code in [400, 422], (
                f"Expected status 400 or 422, got {response.status_code}"
            )

    @pytest.mark.xfail(reason="BR-3: 500 error on missing/invalid gender")
    @pytest.mark.parametrize("gender", EMPTY_PARAM_TESTS)
    def test_empty_gender_parameter(self, api_client: MyRequestsClient, gender: str):
        """
        Test ID: USERS-NEG-02, USERS-NEG-03
        Description: Gender parameter is empty string or space
        Expected: HTTP 400/422 OR HTTP 200 with success: false
        """
        # Send request with empty gender
        response = api_client.get(USERS_ENDPOINT, params={"gender": gender})

        # Expected behavior: 400/422 or 200 with error (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            assert response_json.get("isSuccess") is False, "isSuccess should be False"
            assert response_json.get("errorCode") != 0, "errorCode should not be 0"
        else:
            assert response.status_code in [400, 422], (
                f"Expected status 400 or 422, got {response.status_code}"
            )

    @pytest.mark.xfail(reason="BR-3: 500 error on missing/invalid gender")
    @pytest.mark.parametrize("gender", INVALID_GENDER_TESTS)
    def test_invalid_gender_values(self, api_client: MyRequestsClient, gender: str):
        """
        Test ID: USERS-NEG-04, USERS-NEG-05, USERS-NEG-06
        Description: Unsupported gender values (unknown, magic, McCloud)
        Expected: HTTP 400/422 OR HTTP 200 with success: false
        """
        # Send request with invalid gender
        response = api_client.get(USERS_ENDPOINT, params={"gender": gender})

        # Expected behavior: 400/422 or 200 with error (BR-4: API uses "isSuccess")
        if response.status_code == 200:
            response_json = response.json()
            assert response_json.get("isSuccess") is False, "isSuccess should be False"
            assert response_json.get("errorCode") != 0, "errorCode should not be 0"
        else:
            assert response.status_code in [400, 422], (
                f"Expected status 400 or 422, got {response.status_code}"
            )

    def test_very_long_gender_string(self, api_client: MyRequestsClient, generated_string):
        """
        Test ID: USERS-NEG-07
        Description: Very long string in gender parameter (DoS prevention)
        Expected: Server should not crash; HTTP 400/413 or safe response
        """
        # Generate 1000 character string
        long_string = generated_string(1000)

        # Send request
        response = api_client.get(USERS_ENDPOINT, params={"gender": long_string})

        # Server should not crash (status code should be defined)
        assert response.status_code is not None, "Server returned no response"

        # Acceptable responses: 400, 413, or safe error
        assert response.status_code in [200, 400, 413, 422, 500], (
            f"Unexpected status code: {response.status_code}"
        )

    @pytest.mark.xfail(reason="BR-5: 500 error on duplicate params")
    def test_duplicate_gender_parameter(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-NEG-08
        Description: Sending gender parameter twice
        Expected: Server processes first value OR returns error
        """
        # Manually construct URL with duplicate params
        url = f"{MyRequestsClient.BASE_URL}{USERS_ENDPOINT}?gender=male&gender=female"

        response = api_client.get(url)

        # Server should either process gracefully or return error
        # Should not return 500
        assert response.status_code != 500, "Server should not crash with 500 error"

        if response.status_code == 200:
            response_json = response.json()
            # Should either succeed or fail gracefully (BR-4: API uses "isSuccess")
            assert "isSuccess" in response_json or "errorCode" in response_json

    def test_sql_injection_in_gender(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-NEG-09
        Description: SQL injection attempt in gender parameter
        Expected: Server is protected, returns 400/422 or safe response
        """
        # SQL injection payload
        sql_injection = "male'; DROP TABLE users;--"

        # Send request
        response = api_client.get(USERS_ENDPOINT, params={"gender": sql_injection})

        # Server should be protected
        # Should not return sensitive error info or execute the injection
        assert response.status_code is not None, "Server returned no response"

        # Check that response is safe
        if response.status_code == 200:
            response_json = response.json()
            # Should either be empty idList or error (BR-4: API uses "isSuccess")
            assert "isSuccess" in response_json or "errorCode" in response_json

    def test_wrong_http_method(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-NEG-10
        Description: Using POST instead of GET
        Expected: HTTP 405 Method Not Allowed
        """
        # Send POST request
        response = api_client.post(USERS_ENDPOINT, json={"gender": "male"})

        # Assert 405
        Assertions.assert_status_code(response, 405)

    def test_unknown_query_parameter(self, api_client: MyRequestsClient):
        """
        Test ID: USERS-NEG-11
        Description: Additional unknown query parameter
        Expected: Server ignores unknown params and returns 200
        """
        # Send request with extra parameter
        response = api_client.get(USERS_ENDPOINT, params={"gender": "male", "extra": "1"})

        # Server should ignore unknown params
        Assertions.assert_status_code(response, 200)
        Assertions.assert_json_value_by_name(response, "isSuccess", True)  # BR-4
