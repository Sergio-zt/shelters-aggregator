from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from backend.app.api.filters import router as filters_router
from backend.app.api.places import router as places_router
from backend.app.api.visitors import router as visitor_router
from backend.app.api.reviews import router as review_router

app = FastAPI(
    title="Shelters Aggregator API",
    version="0.1.0",
)

app.include_router(visitor_router)
app.include_router(places_router)
app.include_router(filters_router)
app.include_router(review_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://sergio-zt.github.io",
        "http://localhost:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
