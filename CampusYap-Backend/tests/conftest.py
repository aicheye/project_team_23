import os
import sys

# Make project root importable so `import src` works during tests
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from unittest.mock import patch

import pytest
from src.app import create_app
from src.models import db


@pytest.fixture(scope='module')
def test_client():
    # Create a test application
    app = create_app()
    app.config['TESTING'] = True
    app.config['PROPAGATE_EXCEPTIONS'] = True

    # Mock Mailtrap to prevent actual email sending
    with patch('src.services.mailtrap') as mock_mailtrap:
        # Create a test client using the Flask application configured for testing
        with app.test_client() as testing_client:
            # Establish an application context
            with app.app_context():
                # Create the database and the database table once per module
                db.create_all()
                yield testing_client  # this is where the testing happens!
                # Only remove the session on teardown; keep the schema in place
                db.session.remove()


@pytest.fixture(scope='function')
def init_database(test_client):
    """Provide a clean database state for each test using transactions.

    This fixture wraps each test in a database transaction that gets rolled back
    after the test completes. This preserves any existing data in the database
    while ensuring test isolation.
    """
    # Start a new transaction
    connection = db.engine.connect()
    transaction = connection.begin()

    # Temporarily replace the session with one bound to our transaction
    original_session = db.session
    # Create a session factory bound to the connection and use a scoped session
    from sqlalchemy.orm import scoped_session, sessionmaker

    SessionFactory = sessionmaker(bind=connection)
    db.session = scoped_session(SessionFactory)

    yield db  # this is where the testing happens!

    # Rollback the transaction to undo all changes made during the test
    db.session.close()
    transaction.rollback()
    connection.close()

    # Restore the original session
    db.session = original_session
