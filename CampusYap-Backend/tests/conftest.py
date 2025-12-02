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
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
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
    """Provide a clean database state for each test without dropping the schema.

    The module-scoped `test_client` fixture creates the database schema once using
    `db.create_all()`. Dropping tables at function teardown removes the schema and
    causes later tests that rely on the schema to fail. To avoid that, this
    fixture truncates (deletes rows from) every table before and after each
    test, isolating test data while preserving the schema.
    """
    # Ensure schema exists (safe no-op if already created)
    db.create_all()

    # Truncate all tables before the test to ensure a clean state
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.commit()

    yield db  # this is where the testing happens!

    # Rollback any open transaction, then truncate tables again to clean up
    db.session.rollback()
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.commit()
    db.session.remove()
