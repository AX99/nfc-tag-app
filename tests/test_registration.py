from urllib.parse import urlparse

import pytest

from tests.conftest import AUTHORIZED_UUID, OWNER, REGISTERED_UUID, UNKNOWN_UUID

NEW_OWNER = {
    "owner_name": "Nina New",
    "owner_email": "nina.new@example.com",
    "owner_phone": "+44 7700 900456",
}


def location(response):
    return urlparse(response.headers["Location"]).path


def test_successful_registration_redirects_to_home(client):
    response = client.post(f"/api/register_tag/{AUTHORIZED_UUID}", data=NEW_OWNER)

    assert response.status_code == 302
    assert location(response) == "/"


def test_successful_registration_stores_owner_details(client, fake_db):
    client.post(f"/api/register_tag/{AUTHORIZED_UUID}", data=NEW_OWNER)

    stored = fake_db.doc("registered_tags", AUTHORIZED_UUID)
    assert stored is not None
    for field, value in NEW_OWNER.items():
        assert stored[field] == value


def test_successful_registration_marks_authorized_tag_registered(client, fake_db):
    client.post(f"/api/register_tag/{AUTHORIZED_UUID}", data=NEW_OWNER)

    assert fake_db.doc("authorized_tags", AUTHORIZED_UUID)["registered"] is True


def test_registering_an_already_registered_tag_redirects(client):
    response = client.post(f"/api/register_tag/{REGISTERED_UUID}", data=NEW_OWNER)

    assert response.status_code == 302


def test_registering_an_already_registered_tag_keeps_original_owner(client, fake_db):
    client.post(f"/api/register_tag/{REGISTERED_UUID}", data=NEW_OWNER)

    stored = fake_db.doc("registered_tags", REGISTERED_UUID)
    for field, value in OWNER.items():
        assert stored[field] == value


def test_registering_a_tag_that_is_not_authorized_redirects(client):
    response = client.post(f"/api/register_tag/{UNKNOWN_UUID}", data=NEW_OWNER)

    assert response.status_code == 302


def test_registering_a_tag_that_is_not_authorized_writes_nothing(client, fake_db):
    client.post(f"/api/register_tag/{UNKNOWN_UUID}", data=NEW_OWNER)

    assert fake_db.doc("registered_tags", UNKNOWN_UUID) is None
    assert fake_db.doc("authorized_tags", UNKNOWN_UUID) is None


@pytest.mark.parametrize("missing", ["owner_name", "owner_email", "owner_phone"])
def test_registration_with_a_missing_field_redirects(client, missing):
    data = {k: v for k, v in NEW_OWNER.items() if k != missing}

    response = client.post(f"/api/register_tag/{AUTHORIZED_UUID}", data=data)

    assert response.status_code == 302


@pytest.mark.parametrize("missing", ["owner_name", "owner_email", "owner_phone"])
def test_registration_with_a_missing_field_writes_nothing(client, fake_db, missing):
    data = {k: v for k, v in NEW_OWNER.items() if k != missing}

    client.post(f"/api/register_tag/{AUTHORIZED_UUID}", data=data)

    assert fake_db.doc("registered_tags", AUTHORIZED_UUID) is None
    assert fake_db.doc("authorized_tags", AUTHORIZED_UUID)["registered"] is False
