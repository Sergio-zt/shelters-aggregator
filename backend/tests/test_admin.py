import uuid

import pytest

from backend.app.admin import ReviewAdmin
from backend.app.core.config import settings
from backend.app.models.places import Place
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
