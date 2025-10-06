"""
HTTP Client wrapper using requests library for API testing.
Author: Misha Andreev
"""
import requests
from logger import Logger
from typing import Any, Optional


class MyRequestsClient:
    """
    A wrapper around the requests library that provides standardized HTTP methods
    with automatic logging for API testing.
    """
    BASE_URL = "https://hr-challenge.dev.tapyou.com"

    @staticmethod
    def request(
            method: str,
            path: str,
            params: Optional[dict[str, Any]] = None,
            data: Optional[dict[str, Any]] = None,
            headers: Optional[dict[str, str]] = None,
            json: Optional[dict[str, Any]] = None
    ) -> requests.Response:
        """
        A universal method for all HTTP requests (GET, POST, PUT, PATCH, DELETE).
        Logs the request and response.

        Args:
            method: HTTP method (GET, POST, PUT, PATCH, DELETE)
            path: API endpoint path (e.g., '/api/test/users')
            params: Query parameters for GET requests
            data: Form data for POST/PUT/PATCH requests
            headers: HTTP headers
            json: JSON payload for POST/PUT/PATCH requests

        Returns:
            requests.Response object
        """
        return MyRequestsClient._send(method, path, params, data, headers, json)

    @staticmethod
    def get(
            path: str,
            params: Optional[dict[str, Any]] = None,
            headers: Optional[dict[str, str]] = None
    ) -> requests.Response:
        """
        Sends a GET request.

        Args:
            path: API endpoint path
            params: Query parameters
            headers: HTTP headers

        Returns:
            requests.Response object
        """
        return MyRequestsClient.request('GET', path, params=params, headers=headers)

    @staticmethod
    def post(
            path: str,
            data: Optional[dict[str, Any]] = None,
            headers: Optional[dict[str, str]] = None,
            json: Optional[dict[str, Any]] = None
    ) -> requests.Response:
        """
        Sends a POST request.

        Args:
            path: API endpoint path
            data: Form data
            headers: HTTP headers
            json: JSON payload

        Returns:
            requests.Response object
        """
        return MyRequestsClient.request('POST', path, data=data, headers=headers, json=json)

    @staticmethod
    def put(
            path: str,
            data: Optional[dict[str, Any]] = None,
            headers: Optional[dict[str, str]] = None,
            json: Optional[dict[str, Any]] = None
    ) -> requests.Response:
        """
        Sends a PUT request.

        Args:
            path: API endpoint path
            data: Form data
            headers: HTTP headers
            json: JSON payload

        Returns:
            requests.Response object
        """
        return MyRequestsClient.request('PUT', path, data=data, headers=headers, json=json)

    @staticmethod
    def patch(
            path: str,
            data: Optional[dict[str, Any]] = None,
            headers: Optional[dict[str, str]] = None,
            json: Optional[dict[str, Any]] = None
    ) -> requests.Response:
        """
        Sends a PATCH request.

        Args:
            path: API endpoint path
            data: Form data
            headers: HTTP headers
            json: JSON payload

        Returns:
            requests.Response object
        """
        return MyRequestsClient.request('PATCH', path, data=data, headers=headers, json=json)

    @staticmethod
    def delete(
            path: str,
            headers: Optional[dict[str, str]] = None
    ) -> requests.Response:
        """
        Sends a DELETE request.

        Args:
            path: API endpoint path
            headers: HTTP headers

        Returns:
            requests.Response object
        """
        return MyRequestsClient.request('DELETE', path, headers=headers)

    @staticmethod
    def _send(
            method: str,
            path: str,
            params: Optional[dict[str, Any]],
            data: Optional[dict[str, Any]],
            headers: Optional[dict[str, str]],
            json: Optional[dict[str, Any]]
    ) -> requests.Response:
        """
        Sends an HTTP request using requests library.
        Logs the request and response.

        Args:
            method: HTTP method
            path: API endpoint path
            params: Query parameters
            data: Form data
            headers: HTTP headers
            json: JSON payload

        Returns:
            requests.Response object

        Raises:
            ValueError: If an invalid HTTP method is provided
        """
        # Build full URL
        url = MyRequestsClient.BASE_URL + path

        # Prepare headers
        headers = headers or {}

        # Log request
        request_data = json if json is not None else data
        Logger.add_request(url=url, data=request_data, headers=headers, method=method)

        # Execute request
        method_upper = method.upper()
        try:
            if method_upper == 'GET':
                response = requests.get(url, params=params, headers=headers)
            elif method_upper == 'POST':
                response = requests.post(url, params=params, data=data, headers=headers, json=json)
            elif method_upper == 'PUT':
                response = requests.put(url, params=params, data=data, headers=headers, json=json)
            elif method_upper == 'PATCH':
                response = requests.patch(url, params=params, data=data, headers=headers, json=json)
            elif method_upper == 'DELETE':
                response = requests.delete(url, headers=headers)
            else:
                raise ValueError(f'Invalid HTTP method "{method}"')
        except requests.exceptions.RequestException as e:
            Logger.log_message(f"Request failed: {e}", level='error')
            raise

        # Log response
        Logger.add_response(
            status_code=response.status_code,
            response_body=response.text,
            headers=dict(response.headers)
        )

        return response
