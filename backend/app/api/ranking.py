from fastapi import APIRouter
from pydantic import BaseModel

from app.schemas.search import RankingWeights

router = APIRouter()


class RankingPreset(BaseModel):
    name: str
    description: str
    weights: RankingWeights


# Predefined ranking presets
PRESETS = [
    RankingPreset(
        name="balanced",
        description="Balanced weights for all factors",
        weights=RankingWeights(
            price=1.0,
            area=0.8,
            metro_distance=0.8,
            floor=0.5,
            photos_count=0.3,
        ),
    ),
    RankingPreset(
        name="budget",
        description="Prioritize lower price",
        weights=RankingWeights(
            price=2.0,
            area=0.5,
            metro_distance=0.5,
            floor=0.3,
            photos_count=0.2,
        ),
    ),
    RankingPreset(
        name="location",
        description="Prioritize metro proximity",
        weights=RankingWeights(
            price=0.5,
            area=0.5,
            metro_distance=2.0,
            floor=0.3,
            photos_count=0.2,
        ),
    ),
    RankingPreset(
        name="space",
        description="Prioritize larger area",
        weights=RankingWeights(
            price=0.5,
            area=2.0,
            metro_distance=0.5,
            floor=0.5,
            photos_count=0.3,
        ),
    ),
]


@router.get("/presets", response_model=list[RankingPreset])
def get_presets():
    """Get available ranking presets."""
    return PRESETS


@router.get("/presets/{name}", response_model=RankingPreset)
def get_preset(name: str):
    """Get a specific ranking preset."""
    for preset in PRESETS:
        if preset.name == name:
            return preset

    return PRESETS[0]  # Default to balanced
