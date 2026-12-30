"""Tests for Pydantic schemas."""
import pytest
from pydantic import ValidationError

from app.schemas.search import SearchCriteria, RankingWeights, DealType
from app.schemas.flat import FlatCreate, FlatResponse


class TestSearchCriteria:
    def test_default_values(self):
        criteria = SearchCriteria()
        assert criteria.deal_type == DealType.RENT
        assert criteria.city == "Москва"
        assert criteria.sites == ["cian", "avito", "yandex"]
        assert criteria.not_first_floor is False
        assert criteria.not_last_floor is False

    def test_custom_values(self):
        criteria = SearchCriteria(
            deal_type=DealType.SALE,
            city="Санкт-Петербург",
            price_min=5000000,
            price_max=10000000,
            rooms_min=2,
            rooms_max=3,
            area_min=50.0,
            area_max=80.0,
            not_first_floor=True,
            sites=["cian"],
        )
        assert criteria.deal_type == DealType.SALE
        assert criteria.price_min == 5000000
        assert criteria.rooms_max == 3
        assert criteria.sites == ["cian"]


class TestRankingWeights:
    def test_default_values(self):
        weights = RankingWeights()
        assert weights.price == 1.0
        assert weights.area == 0.5
        assert weights.metro_distance == 0.8
        assert weights.floor == 0.3
        assert weights.photos_count == 0.2

    def test_weight_bounds(self):
        # Valid weights
        weights = RankingWeights(price=0, area=10)
        assert weights.price == 0
        assert weights.area == 10

        # Invalid weights should raise
        with pytest.raises(ValidationError):
            RankingWeights(price=-1)

        with pytest.raises(ValidationError):
            RankingWeights(area=11)


class TestFlatCreate:
    def test_minimal_flat(self):
        flat = FlatCreate(
            source="cian",
            external_id="123456",
            url="https://cian.ru/flat/123456/",
            price=50000,
            address="ул. Тестовая, д. 1",
        )
        assert flat.source == "cian"
        assert flat.price == 50000
        assert flat.rooms is None
        assert flat.photos == []

    def test_full_flat(self):
        flat = FlatCreate(
            source="avito",
            external_id="789",
            url="https://avito.ru/item/789",
            price=35000,
            rooms=2,
            area=55.5,
            floor=7,
            total_floors=12,
            address="ул. Примерная, д. 10",
            metro_station="Парк Культуры",
            metro_distance_min=5,
            district="ЦАО",
            description="Отличная квартира",
            photos=["photo1.jpg", "photo2.jpg"],
        )
        assert flat.rooms == 2
        assert flat.area == 55.5
        assert flat.metro_distance_min == 5
        assert len(flat.photos) == 2
