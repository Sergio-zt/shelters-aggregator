from uuid import UUID

from fastapi import Cookie, HTTPException


def get_visitor_id(visitor_id: str | None = Cookie(default=None)) -> UUID:
    """Return the validated visitor cookie required by write endpoints."""
    if visitor_id is None:
        raise HTTPException(
            status_code=400,
            detail="Visitor id not provided",
        )

    try:
        return UUID(visitor_id)
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid visitor id",
        ) from exc
