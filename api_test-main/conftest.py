"""
Pytest configuration and fixtures for API testing.
Author: Misha Andreev
"""
import pytest
import random
import string
from typing import Callable
from my_requests_class import MyRequestsClient


# ==============================
# Fixtures for API Client
# ==============================
@pytest.fixture
def api_client() -> MyRequestsClient:
    """Returns an instance of MyRequestsClient for API testing."""
    return MyRequestsClient()


# ==============================
# Fixtures for Utility Functions
# ==============================
@pytest.fixture
def n_numbered_chars() -> Callable[[int], str]:
    """Returns a function to generate a random alphanumeric string of a given length."""

    def internal(n: int) -> str:
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=n))

    return internal


@pytest.fixture
def generated_string(n_numbered_chars: Callable[[int], str]) -> Callable[[int], str]:
    """Returns a function that generates a random alphanumeric string of a given length."""
    return n_numbered_chars
