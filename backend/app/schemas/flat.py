from datetime import datetime

from pydantic import BaseModel


class FlatBase(BaseModel):
    source: str
    external_id: str
    url: str
    price: int
    rooms: int | None = None
    area: float | None = None
    floor: int | None = None
    total_floors: int | None = None
    address: str
    metro_station: str | None = None
    metro_distance_min: int | None = None
    district: str | None = None
    description: str | None = None
    photos: list[str] = []
    published_at: datetime | None = None


class FlatCreate(FlatBase):
    pass


class FlatResponse(FlatBase):
    id: int
    scraped_at: datetime
    score: float | None = None  # Ranking score when returned as search result

    class Config:
        from_attributes = True
