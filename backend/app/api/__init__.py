from fastapi import APIRouter

from app.api import ranking, search, sheets, sites

api_router = APIRouter()
api_router.include_router(search.router, prefix="/search", tags=["search"])
api_router.include_router(sites.router, prefix="/sites", tags=["sites"])
api_router.include_router(sheets.router, prefix="/sheets", tags=["sheets"])
api_router.include_router(ranking.router, prefix="/ranking", tags=["ranking"])
