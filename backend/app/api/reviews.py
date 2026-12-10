from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.app.core.dependencies import get_visitor_id
from backend.app.core.rate_limiter import check_rate_limit
from backend.app.crud.reviews import add_review, get_reviews
from backend.app.db.database import get_db
from backend.app.schemas.reviews import ReviewResponse, ReviewCreate

router = APIRouter()


@router.post(
    "/reviews",
    tags=["reviews"],
    status_code=201,
    response_model=ReviewResponse,
    summary="Add a website review",
    description="Create a review about the website."
    " Requires a valid visitor ID cookie.",
)
async def create_website_review(
    data: ReviewCreate,
    visitor_id: Annotated[UUID, Depends(get_visitor_id)],
    db: AsyncSession = Depends(get_db),
):
    check_rate_limit(str(visitor_id))

    try:
        return await add_review(db, data, visitor_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post(
    "/places/{place_id}/reviews",
    tags=["reviews"],
    status_code=201,
    response_model=ReviewResponse,
    summary="Add a place review",
    description="Create a review for a specific place."
    " Requires a valid place ID and visitor ID cookie.",
)
async def create_place_review(
    place_id: int,
    data: ReviewCreate,
    visitor_id: Annotated[UUID, Depends(get_visitor_id)],
    db: AsyncSession = Depends(get_db),
):
    check_rate_limit(str(visitor_id))

    try:
        return await add_review(db, data, visitor_id, place_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get(
    "/reviews",
    tags=["reviews"],
    response_model=list[ReviewResponse],
    summary="Get website reviews",
    description="Retrieve all reviews submitted about the website,"
    " ordered from newest to oldest.",
)
async def get_reviews_for_website(
    skip: int = Query(default=0, ge=0),
    limit: int | None = Query(default=None, gt=0, le=100),
    db: AsyncSession = Depends(get_db),
):
    return await get_reviews(db, skip=skip, limit=limit)


@router.get(
    "/places/{place_id}/reviews",
    tags=["reviews"],
    response_model=list[ReviewResponse],
    summary="Get reviews for a place",
    description="Retrieve all reviews for a specific place,"
    " ordered from newest to oldest."
    " Returns 404 if the place does not exist.",
)
async def get_reviews_for_place(
    place_id: int,
    skip: int = Query(default=0, ge=0),
    limit: int | None = Query(default=None, gt=0, le=100),
    db: AsyncSession = Depends(get_db),
):
    try:
        return await get_reviews(db, place_id, skip=skip, limit=limit)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
