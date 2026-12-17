import firebase_admin
import pytest
from firebase_admin import credentials, firestore

from factory import create_app
from src.firebase_init import firebase_init
from tests.conftest import TestConfig
from tests.fakes import FakeFirestore


def test_create_app_can_be_called_twice(fake_db):
    first = create_app(TestConfig, db=fake_db)
    second = create_app(TestConfig, db=FakeFirestore())

    assert first is not second


def test_initialize_firebase_can_be_called_twice(monkeypatch):
    apps = {}

    def fake_initialize_app(credential=None, *args, **kwargs):
        if "[DEFAULT]" in apps:
            raise ValueError("The default Firebase app already exists.")
        apps["[DEFAULT]"] = object()
        return apps["[DEFAULT]"]

    def fake_get_app(name="[DEFAULT]"):
        if name not in apps:
            raise ValueError("The default Firebase app does not exist.")
        return apps[name]

    monkeypatch.setattr(credentials, "Certificate", lambda path: object())
    monkeypatch.setattr(firestore, "client", lambda *args, **kwargs: FakeFirestore())
    monkeypatch.setattr(firebase_admin, "initialize_app", fake_initialize_app)
    monkeypatch.setattr(firebase_admin, "get_app", fake_get_app)
    monkeypatch.setattr(firebase_init, "initialize_app", fake_initialize_app)
    # Cover an implementation that imports get_app by name.
    monkeypatch.setattr(firebase_init, "get_app", fake_get_app, raising=False)

    firebase_init.initialize_firebase("test-db")
    firebase_init.initialize_firebase("test-db")


@pytest.mark.xfail(strict=True, reason="secret key is not loaded from the environment yet")
def test_secret_key_is_loaded_from_environment(monkeypatch, fake_db):
    monkeypatch.setenv("SECRET_KEY", "key-from-environment")

    app = create_app(db=fake_db)

    assert app.config["SECRET_KEY"] == "key-from-environment"
