import pytest

from tests.conftest import OWNER, REGISTERED_UUID, UNKNOWN_UUID

FINDER = {
    "tag_uuid": REGISTERED_UUID,
    "finder_name": "Fred Finder",
    "finder_contact": "fred@example.org",
    "message": "Found it near the station.",
}


def test_valid_notification_returns_success_json(client):
    response = client.post("/api/notify_owner", data=FINDER)

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_valid_notification_is_stored(client, fake_db):
    client.post("/api/notify_owner", data=FINDER)

    stored = fake_db.all_docs("notifications")
    assert len(stored) == 1
    for field, value in FINDER.items():
        assert stored[0][field] == value


@pytest.mark.parametrize("missing", ["tag_uuid", "finder_name", "finder_contact"])
def test_notification_with_a_missing_field_is_rejected(client, missing):
    data = {k: v for k, v in FINDER.items() if k != missing}

    response = client.post("/api/notify_owner", data=data)

    assert response.status_code == 400


@pytest.mark.parametrize("missing", ["tag_uuid", "finder_name", "finder_contact"])
def test_notification_with_a_missing_field_stores_nothing(client, fake_db, missing):
    data = {k: v for k, v in FINDER.items() if k != missing}

    client.post("/api/notify_owner", data=data)

    assert fake_db.all_docs("notifications") == []


def test_notification_for_an_unknown_tag_returns_404(client):
    response = client.post("/api/notify_owner", data={**FINDER, "tag_uuid": UNKNOWN_UUID})

    assert response.status_code == 404


def test_notification_for_an_unknown_tag_stores_nothing(client, fake_db):
    client.post("/api/notify_owner", data={**FINDER, "tag_uuid": UNKNOWN_UUID})

    assert fake_db.all_docs("notifications") == []


def test_finder_page_does_not_expose_owner_details(client):
    response = client.get(f"/tag/{REGISTERED_UUID}")

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    for value in OWNER.values():
        assert value not in body


def test_notification_response_does_not_expose_owner_details(client):
    response = client.post("/api/notify_owner", data=FINDER)

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    for value in OWNER.values():
        assert value not in body
