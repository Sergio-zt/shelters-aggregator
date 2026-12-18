"""Admin panel for moderators (SQLAdmin), opens at /admin.

The moderator can:
- approve or reject reviews (only the status can be changed);
- approve or reject suggested shelters (only the status can be changed);
- create and edit shelters, e.g. copy an approved suggestion to the map.
Nothing can be deleted here, so a wrong click doesn't remove data.
"""

import secrets

from sqladmin import Admin, ModelView
from sqladmin.authentication import AuthenticationBackend
from wtforms import FloatField, SelectField

from backend.app.core.config import settings
from backend.app.crud.reviews import update_reviews_count
from backend.app.db.database import engine
from backend.app.models.places import Place, SuggestedPlace
from backend.app.models.reviews import Review

# The same statuses for reviews and suggested shelters.
# A dropdown instead of a text field, so the moderator can't make a typo
STATUS_CHOICES = [
    ("pending", "pending"),
    ("approved", "approved"),
    ("rejected", "rejected"),
]


def is_same(value, expected):
    # compare_digest takes the same time for any wrong value,
    # so the password can't be guessed by measuring the answer time
    return secrets.compare_digest(value.encode(), expected.encode())


class AdminAuth(AuthenticationBackend):
    async def login(self, request):
        form = await request.form()
        username = form.get("username", "")
        password = form.get("password", "")

        # No login in settings -> nobody can log in
        if not settings.admin_username or not settings.admin_password:
            return False

        if is_same(username, settings.admin_username) and is_same(
            password, settings.admin_password
        ):
            # The session is saved in a signed cookie
            request.session.update({"admin": True})
            return True

        return False

    async def logout(self, request):
        request.session.clear()
        return True

    async def authenticate(self, request):
        # Called for every admin page: only logged in users can see it
        return request.session.get("admin", False)


class ReviewAdmin(ModelView, model=Review):
    name = "Review"
    name_plural = "Reviews"

    column_list = [
        Review.id,
        Review.status,
        Review.place_id,
        Review.author_name,
        Review.text,
        Review.created_at,
    ]
    column_sortable_list = [Review.status, Review.created_at]
    # Newest first
    column_default_sort = [(Review.created_at, True)]

    can_create = False
    can_delete = False

    # Only the status can be changed, other fields are read only
    form_columns = [Review.status]
    form_overrides = {"status": SelectField}
    form_args = {"status": {"choices": STATUS_CHOICES}}

    async def after_model_change(self, data, model, is_created, request, session=None):
        # The status changed, so the number of approved reviews may change too
        if model.place_id is not None:
            await update_reviews_count(session, model.place_id)
            await session.commit()


class SuggestedPlaceAdmin(ModelView, model=SuggestedPlace):
    name = "Suggested place"
    name_plural = "Suggested places"

    column_list = [
        SuggestedPlace.id,
        SuggestedPlace.status,
        SuggestedPlace.address,
        SuggestedPlace.type,
        SuggestedPlace.facilities,
        SuggestedPlace.details,
        SuggestedPlace.created_at,
    ]
    column_sortable_list = [SuggestedPlace.status, SuggestedPlace.created_at]
    column_default_sort = [(SuggestedPlace.created_at, True)]

    can_create = False
    can_delete = False

    form_columns = [SuggestedPlace.status]
    form_overrides = {"status": SelectField}
    form_args = {"status": {"choices": STATUS_CHOICES}}


class PlaceAdmin(ModelView, model=Place):
    name = "Place"
    name_plural = "Places"

    column_list = [Place.id, Place.name, Place.address, Place.type, Place.district]
    column_searchable_list = [Place.address]

    can_delete = False

    # Text fields are JSON with languages, e.g. {"uk": "вул. Хрещатик, 1"}.
    # reviews_count is not here: it is counted automatically
    form_columns = [
        Place.name,
        Place.address,
        Place.type,
        Place.district,
        Place.latitude,
        Place.longitude,
        Place.capacity_tier,
        Place.operating_hours,
        Place.comfort_index,
        Place.facilities,
    ]
    # SQLAdmin has no field for Float columns, so we choose it ourselves
    form_overrides = {"latitude": FloatField, "longitude": FloatField}


def setup_admin(app):
    admin = Admin(
        app,
        engine,
        title="Shelters admin",
        authentication_backend=AdminAuth(secret_key=settings.admin_secret_key),
    )
    admin.add_view(ReviewAdmin)
    admin.add_view(SuggestedPlaceAdmin)
    admin.add_view(PlaceAdmin)
