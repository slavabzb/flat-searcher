"""Tests for the ranking service."""
import json

from app.models import Flat
from app.schemas.search import DealType, RankingWeights, SearchCriteria
from app.services.ranker import Ranker


def create_flat(**kwargs) -> Flat:
    """Helper to create a Flat object for testing."""
    defaults = {
        "id": 1,
        "source": "cian",
        "external_id": "123",
        "url": "https://cian.ru/flat/123/",
        "price": 50000,
        "rooms": 2,
        "area": 50.0,
        "floor": 5,
        "total_floors": 9,
        "address": "ул. Тестовая, д. 1",
        "metro_station": "Арбатская",
        "metro_distance_min": 10,
        "district": None,
        "description": None,
        "photos": json.dumps(["photo1.jpg", "photo2.jpg"]),
        "published_at": None,
    }
    defaults.update(kwargs)
    flat = Flat()
    for key, value in defaults.items():
        setattr(flat, key, value)
    return flat


class TestRanker:
    def test_rank_empty_list(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
        )
        weights = RankingWeights()

        result = ranker.rank([], criteria, weights)
        assert result == []

    def test_rank_single_flat(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=60000,
        )
        weights = RankingWeights(price=1.0, area=0.5, metro_distance=0.8)

        flat = create_flat(price=50000, area=55.0, metro_distance_min=5)
        result = ranker.rank([flat], criteria, weights)

        assert len(result) == 1
        assert result[0][0] == flat
        assert result[0][1] > 0  # Has some score

    def test_rank_sorts_by_score_descending(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=100000,
        )
        weights = RankingWeights(price=2.0, area=0.5, metro_distance=1.0)

        # Cheap flat close to metro should rank higher
        cheap_close = create_flat(id=1, price=30000, metro_distance_min=3)
        expensive_far = create_flat(id=2, price=90000, metro_distance_min=20)

        result = ranker.rank([expensive_far, cheap_close], criteria, weights)

        assert result[0][0].id == 1  # Cheap/close should be first
        assert result[1][0].id == 2
        assert result[0][1] > result[1][1]  # Higher score

    def test_price_weight_affects_ranking(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=100000,
        )

        cheap = create_flat(id=1, price=30000, area=30.0)
        large = create_flat(id=2, price=80000, area=100.0)

        # With high price weight, cheap wins
        weights_price = RankingWeights(price=2.0, area=0.1)
        result = ranker.rank([cheap, large], criteria, weights_price)
        assert result[0][0].id == 1

        # With high area weight, large wins
        weights_area = RankingWeights(price=0.1, area=2.0)
        result = ranker.rank([cheap, large], criteria, weights_area)
        assert result[0][0].id == 2

    def test_metro_distance_scoring(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=100000,
        )
        weights = RankingWeights(price=0.1, metro_distance=2.0)

        close = create_flat(id=1, metro_distance_min=2)
        far = create_flat(id=2, metro_distance_min=25)

        result = ranker.rank([far, close], criteria, weights)
        assert result[0][0].id == 1  # Close to metro wins

    def test_floor_penalties(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=100000,
            not_first_floor=True,
            not_last_floor=True,
        )
        weights = RankingWeights(price=0.1, floor=2.0)

        first_floor = create_flat(id=1, floor=1, total_floors=9)
        middle_floor = create_flat(id=2, floor=5, total_floors=9)
        last_floor = create_flat(id=3, floor=9, total_floors=9)

        result = ranker.rank([first_floor, middle_floor, last_floor], criteria, weights)

        # Middle floor should rank highest
        assert result[0][0].id == 2

    def test_photos_count_scoring(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=100000,
        )
        weights = RankingWeights(price=0.1, photos_count=2.0)

        photos_list = ["p1", "p2", "p3", "p4", "p5", "p6", "p7", "p8", "p9", "p10"]
        many_photos = create_flat(id=1, photos=json.dumps(photos_list))
        few_photos = create_flat(id=2, photos=json.dumps(["p1"]))

        result = ranker.rank([few_photos, many_photos], criteria, weights)
        assert result[0][0].id == 1  # More photos wins

    def test_zero_weights_returns_default_score(self):
        ranker = Ranker()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
        )
        weights = RankingWeights(price=0, area=0, metro_distance=0, floor=0, photos_count=0)

        flat = create_flat()
        result = ranker.rank([flat], criteria, weights)

        assert result[0][1] == 50  # Default score
