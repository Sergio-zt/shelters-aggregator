import uuid

from fastapi import Cookie, HTTPException


def parse_visitor_id(visitor_id: str | None) -> uuid.UUID | None:
    if visitor_id is None:
        return None

    try:
        return uuid.UUID(visitor_id)
    except ValueError:
        return None


def get_optional_visitor_id(
    visitor_id: str | None = Cookie(default=None),
) -> uuid.UUID | None:
    return parse_visitor_id(visitor_id)


def get_visitor_id(
    visitor_id: str | None = Cookie(default=None),
) -> uuid.UUID:
    if visitor_id is None:
        raise HTTPException(
            status_code=400,
            detail="Visitor id not provided",
        )

    parsed_id = parse_visitor_id(visitor_id)

    if parsed_id is None:
        raise HTTPException(
            status_code=400,
            detail="Invalid visitor id",
        )

    return parsed_id
