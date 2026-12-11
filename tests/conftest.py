import sys
from pathlib import Path

import dotenv

# src/config.py calls load_dotenv() at import time. Replace it before anything imports the
# app so tests never read a developer's real .env file.
dotenv.load_dotenv = lambda *args, **kwargs: False

# Make the repository root importable (factory, src, tests.fakes).
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import datetime  # noqa: E402

import pytest  # noqa: E402

from factory import create_app  # noqa: E402
from tests.fakes import FakeFirestore  # noqa: E402

AUTHORIZED_UUID = "tag-authorized-1"
REGISTERED_UUID = "tag-registered-1"
UNKNOWN_UUID = "tag-unknown-1"
OWNER = {
    "owner_name": "Olivia Owner",
    "owner_email": "olivia.owner@example.com",
    "owner_phone": "+44 7700 900123",
}


class TestConfig:
    __test__ = False
    TESTING = True
    SECRET_KEY = "test-secret"


@pytest.fixture(autouse=True)
def _no_app_settings_file(monkeypatch):
    """create_app also loads the file named by APP_SETTINGS; keep a local one out of tests."""
    monkeypatch.delenv("APP_SETTINGS", raising=False)


@pytest.fixture
def fake_db():
    db = FakeFirestore()
    now = datetime.datetime.now(datetime.UTC)
    db.collection("authorized_tags").document(AUTHORIZED_UUID).set(
        {"created_at": now, "registered": False}
    )
    db.collection("authorized_tags").document(REGISTERED_UUID).set(
        {"created_at": now, "registered": True}
    )
    db.collection("registered_tags").document(REGISTERED_UUID).set({**OWNER, "created_at": now})
    return db


@pytest.fixture
def app(fake_db):
    return create_app(TestConfig, db=fake_db)


@pytest.fixture
def client(app):
    return app.test_client()
