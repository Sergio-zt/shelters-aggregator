"""Admin panel for moderators (SQLAdmin), opens at /admin.

The moderator can:
- approve or reject reviews (only the status can be changed);
- approve or reject suggested shelters (only the status can be changed);
- create and edit shelters;
- turn a suggestion into a shelter with one button: the form of a new shelter
  opens already filled, the moderator checks it and saves.
Nothing can be deleted here, so a wrong click doesn't remove data.
"""

import asyncio
import secrets
from contextvars import ContextVar

from sqladmin import Admin, ModelView, action
from sqladmin.authentication import AuthenticationBackend
from sqlalchemy import select
from starlette.responses import RedirectResponse
from wtforms import FloatField, SelectField

from backend.app.core.config import settings
from backend.app.core.geocoding import find_coordinates
from backend.app.crud.reviews import update_reviews_count
from backend.app.db.database import SessionLocal, engine
from backend.app.models.places import District, Facility, Place, SuggestedPlace
from backend.app.models.reviews import Review

# The same statuses for reviews and suggested shelters.
# A dropdown instead of a text field, so the moderator can't make a typo
STATUS_CHOICES = [
    ("pending", "pending"),
    ("approved", "approved"),
    ("rejected", "rejected"),
]

# Type codes from the "Add a shelter" form -> type of a shelter, like in our data
TYPES = {
    "metro": {"uk": "метро", "en": "Metro"},
    "basement": {"uk": "підвал", "en": "Basement"},
    "underpass": {"uk": "підземний перехід", "en": "Underground passage"},
    "semi_basement": {"uk": "цокольний поверх", "en": "Semi-basement"},
    "parking": {"uk": "паркінг", "en": "Parking"},
}

# Values for the new shelter form while this request is running.
# A ContextVar is separate for every request, so two moderators don't mix
prefill_data = ContextVar("prefill_data", default=None)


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

    # A button on the suggestion page
    @action(name="create_place", label="Створити укриття", add_in_list=False)
    async def create_place(self, request):
        # Open the new shelter form and tell it which suggestion to use
        suggestion_id = request.query_params.get("pks", "").split(",")[0]
        url = request.url_for("admin:create", identity="place")
        return RedirectResponse(f"{url}?suggestion={suggestion_id}", status_code=302)


async def make_prefill(db, suggestion_id):
    """Values for the new shelter form, taken from the suggestion."""
    suggestion = await db.get(SuggestedPlace, suggestion_id)
    if suggestion is None:
        return None

    result = await db.scalars(
        select(Facility).where(Facility.icon_name.in_(suggestion.facilities or []))
    )
    facilities = result.all()

    data = {
        "address": {"uk": suggestion.address},
        "type": TYPES.get(suggestion.type),
        # Lists in the form are selected by id
        "facilities": [str(facility.id) for facility in facilities],
        "comfort_index": len(facilities),
    }

    # Nominatim waits for the internet, so it runs in a thread
    # and doesn't stop the whole server
    found = await asyncio.to_thread(find_coordinates, suggestion.address)
    if found is not None:
        data["latitude"] = found["latitude"]
        data["longitude"] = found["longitude"]
        result = await db.scalars(
            select(District).where(District.name["uk"].astext == found["district"])
        )
        district = result.first()
        if district is not None:
            data["district"] = str(district.id)

    return data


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

    json_fields = ["name", "address", "type", "capacity_tier", "operating_hours"]

    async def on_model_change(self, data, model, is_created, request):
        # Called before saving. An empty JSON field in the form is {},
        # but the API can't show {} -> save "no value" (NULL) instead
        for field in self.json_fields:
            if data.get(field) == {}:
                data[field] = None

    async def create_context(self, request):
        # Called when the new shelter page opens.
        # Came from the "Створити укриття" button -> remember the suggestion
        if request.method == "GET":
            suggestion_id = request.query_params.get("suggestion")
            if suggestion_id and suggestion_id.isdigit():
                request.session["suggestion_id"] = int(suggestion_id)
                async with SessionLocal() as db:
                    prefill_data.set(await make_prefill(db, int(suggestion_id)))
            else:
                # A usual "+ New Place": don't approve an old suggestion by mistake
                request.session.pop("suggestion_id", None)
        return {}

    async def scaffold_form(self, rules=None):
        form_class = await super().scaffold_form(rules)

        # SQLAdmin always opens an empty form. This form takes the start
        # values from the suggestion, if there are any
        class PrefilledForm(form_class):
            def __init__(self, formdata=None, **kwargs):
                data = prefill_data.get()
                if formdata is None and data:
                    kwargs = {**data, **kwargs}
                super().__init__(formdata, **kwargs)

        return PrefilledForm

    async def after_model_change(self, data, model, is_created, request, session=None):
        # The shelter from a suggestion is saved -> the suggestion is approved
        suggestion_id = request.session.pop("suggestion_id", None)
        if is_created and suggestion_id is not None:
            suggestion = await session.get(SuggestedPlace, suggestion_id)
            if suggestion is not None:
                suggestion.status = "approved"
                await session.commit()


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
