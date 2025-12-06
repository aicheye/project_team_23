"""
Shared pytest configuration and fixtures for CampusYap tests

This file is automatically discovered by pytest and makes fixtures
available to all test files without explicit imports.
"""

import pytest
import sys
import os

# Add backend to path for all tests
backend_path = os.path.join(os.path.dirname(__file__), '..')
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)


def pytest_configure(config):
    """Configure pytest with custom markers"""
    config.addinivalue_line(
        "markers", "benchmark: mark test as a benchmark test"
    )
    config.addinivalue_line(
        "markers", "accuracy: mark test as an accuracy validation test"
    )
    config.addinivalue_line(
        "markers", "slow: mark test as slow running"
    )


@pytest.fixture(scope='session')
def test_config():
    """Test configuration for Flask app"""
    return {
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',
        'SQLALCHEMY_TRACK_MODIFICATIONS': False,
        'VERIFICATION_EXPIRE_MINUTES': 15,
        'WTF_CSRF_ENABLED': False,
    }


# Optional: Auto-use fixture to display test info
@pytest.fixture(autouse=True)
def test_info(request):
    """Print test information"""
    test_name = request.node.name
    print(f"\n▶ Running: {test_name}")
    yield
    print(f"✓ Completed: {test_name}")