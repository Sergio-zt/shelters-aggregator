import uuid
from types import SimpleNamespace

import pytest

from backend.app import admin
from backend.app.admin import ReviewAdmin
from backend.app.core.config import settings
from backend.app.models.places import Place, SuggestedPlace
from backend.app.models.reviews import Review


@pytest.fixture
def admin_login(monkeypatch):
    monkeypatch.setattr(settings, "admin_username", "admin")
    monkeypatch.setattr(settings, "admin_password", "secret")


async def test_admin_needs_login(client):
    response = await client.get("/admin/")

    # Not logged in -> sent to the login page
    assert response.status_code in (302, 303)
    assert "/admin/login" in response.headers["location"]


async def test_admin_login_wrong_password(client, admin_login):
    response = await client.post(
        "/admin/login", data={"username": "admin", "password": "wrong"}
    )

    assert response.status_code == 400


async def test_admin_closed_without_settings(client, monkeypatch):
    # No login in settings: even an empty login and password must not work
    monkeypatch.setattr(settings, "admin_username", None)
    monkeypatch.setattr(settings, "admin_password", None)

    response = await client.post("/admin/login", data={"username": "", "password": ""})

    assert response.status_code == 400


async def test_approve_review_in_admin_updates_count(db_session):
    place = Place(
        address={"uk": "пл. Вокзальна, 1"},
        latitude=50.44,
        longitude=30.49,
    )
    db_session.add(place)
    await db_session.flush()
    review = Review(
        visitor_id=uuid.uuid4(),
        author_name="User",
        text="Good shelter",
        place_id=place.id,
    )
    db_session.add(review)
    await db_session.commit()

    # This is what the admin panel does when the moderator saves the form.
    # The admin panel uses its own database connection, so in the test
    # we call the method directly with the test session
    review.status = "approved"
    await db_session.commit()
    await ReviewAdmin().after_model_change({}, review, False, None, db_session)

    await db_session.refresh(place)
    assert place.reviews_count == 1


async def test_prefill_from_suggestion(
    db_session, test_district, test_facility, monkeypatch
):
    # Instead of a real request to Nominatim
    def fake_find_coordinates(address):
        return {"latitude": 50.45, "longitude": 30.52, "district": "Тестовий Район"}

    monkeypatch.setattr(admin, "find_coordinates", fake_find_coordinates)
    suggestion = SuggestedPlace(
        address="вул. Хрещатик, 22", type="basement", facilities=["ramp", "wifi"]
    )
    db_session.add(suggestion)
    await db_session.commit()

    data = await admin.make_prefill(db_session, suggestion.id)

    assert data["address"] == {"uk": "вул. Хрещатик, 22"}
    assert data["type"] == {"uk": "підвал", "en": "Basement"}
    # Only "ramp" is in the test database, so one facility
    assert data["facilities"] == [str(test_facility.id)]
    assert data["comfort_index"] == 1
    assert data["latitude"] == 50.45
    assert data["longitude"] == 30.52
    assert data["district"] == str(test_district.id)


async def test_prefill_without_coordinates(db_session, monkeypatch):
    # Nominatim didn't find the address: the moderator writes coordinates
    monkeypatch.setattr(admin, "find_coordinates", lambda address: None)
    suggestion = SuggestedPlace(address="вул. Вигадана, 999", type="other")
    db_session.add(suggestion)
    await db_session.commit()

    data = await admin.make_prefill(db_session, suggestion.id)

    assert data["address"] == {"uk": "вул. Вигадана, 999"}
    assert data["type"] is None
    assert "latitude" not in data
    assert "longitude" not in data


async def test_create_place_button_opens_prefilled_form(client, admin_login):
    await client.post("/admin/login", data={"username": "admin", "password": "secret"})

    response = await client.get("/admin/suggested-place/action/create-place?pks=5")

    assert response.status_code == 302
    assert response.headers["location"].endswith("/admin/place/create?suggestion=5")


async def test_saved_place_approves_suggestion(db_session):
    suggestion = SuggestedPlace(address="вул. Хрещатик, 22")
    db_session.add(suggestion)
    await db_session.commit()
    place = Place(address={"uk": "вул. Хрещатик, 22"}, latitude=50.45, longitude=30.52)

    # The admin panel remembers the suggestion in the session
    # when the moderator opens the form by the button
    request = SimpleNamespace(session={"suggestion_id": suggestion.id})
    await admin.PlaceAdmin().after_model_change({}, place, True, request, db_session)

    await db_session.refresh(suggestion)
    assert suggestion.status == "approved"
    assert "suggestion_id" not in request.session


async def test_empty_json_fields_saved_as_null():
    # An empty JSON field in the admin form comes as {}
    data = {
        "name": {"uk": "Житловий будинок"},
        "capacity_tier": {},
        "operating_hours": {},
    }

    await admin.PlaceAdmin().on_model_change(data, None, True, None)

    assert data["name"] == {"uk": "Житловий будинок"}
    assert data["capacity_tier"] is None
    assert data["operating_hours"] is None
