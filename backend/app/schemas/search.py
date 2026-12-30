from datetime import datetime
from enum import StrEnum

from pydantic import BaseModel, Field


class DealType(StrEnum):
    RENT = "rent"
    SALE = "sale"


class SearchCriteria(BaseModel):
    """User-defined search criteria for flats."""

    deal_type: DealType = DealType.RENT

    # Location
    city: str = "Москва"
    districts: list[str] = []
    metro_stations: list[str] = []
    metro_distance_max: int | None = None  # Max walking minutes to metro

    # Price
    price_min: int | None = None
    price_max: int | None = None

    # Flat parameters
    rooms_min: int | None = None
    rooms_max: int | None = None
    area_min: float | None = None
    area_max: float | None = None
    floor_min: int | None = None
    floor_max: int | None = None
    not_first_floor: bool = False
    not_last_floor: bool = False

    # Sites to search
    sites: list[str] = Field(default=["cian", "avito", "yandex"])


class RankingWeights(BaseModel):
    """Weights for ranking flats. Higher weight = more important."""

    price: float = Field(default=1.0, ge=0, le=10)
    area: float = Field(default=0.5, ge=0, le=10)
    metro_distance: float = Field(default=0.8, ge=0, le=10)
    floor: float = Field(default=0.3, ge=0, le=10)
    photos_count: float = Field(default=0.2, ge=0, le=10)


class SearchCreate(BaseModel):
    criteria: SearchCriteria
    ranking_weights: RankingWeights = RankingWeights()


class SearchResponse(BaseModel):
    id: int
    created_at: datetime
    status: str
    error_message: str | None = None
    results_count: int = 0

    class Config:
        from_attributes = True
