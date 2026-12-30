"""Tests for scraper classes."""
import pytest

from app.schemas.search import SearchCriteria, DealType
from app.scrapers.cian import CianScraper
from app.scrapers.avito import AvitoScraper
from app.scrapers.yandex_realty import YandexRealtyScraper


class TestCianScraper:
    def test_build_search_url_rent(self):
        scraper = CianScraper()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=50000,
            rooms_min=1,
            rooms_max=2,
            not_first_floor=True,
        )
        url = scraper.build_search_url(criteria)

        assert "cian.ru" in url
        assert "deal_type=rent" in url
        assert "maxprice=50000" in url
        assert "is_first_floor=0" in url

    def test_build_search_url_sale(self):
        scraper = CianScraper()
        criteria = SearchCriteria(
            deal_type=DealType.SALE,
            city="Москва",
            price_min=5000000,
            price_max=10000000,
        )
        url = scraper.build_search_url(criteria)

        assert "deal_type=sale" in url
        assert "minprice=5000000" in url
        assert "maxprice=10000000" in url

    def test_parse_price(self):
        scraper = CianScraper()
        assert scraper._parse_price("45 000 ₽/мес.") == 45000
        assert scraper._parse_price("1 500 000 ₽") == 1500000
        assert scraper._parse_price("") == 0

    def test_parse_title(self):
        scraper = CianScraper()

        rooms, area = scraper._parse_title("2-комн. кв., 54 м²")
        assert rooms == 2
        assert area == 54.0

        rooms, area = scraper._parse_title("Студия, 28,5 м²")
        assert rooms == 0
        assert area == 28.5

        rooms, area = scraper._parse_title("3-комн. кв., 78 м²")
        assert rooms == 3
        assert area == 78.0

    def test_parse_metro(self):
        scraper = CianScraper()

        station, distance = scraper._parse_metro("Парк Культуры • 5 мин.")
        assert station == "Парк Культуры"
        assert distance == 5

        station, distance = scraper._parse_metro("Арбатская")
        assert station == "Арбатская"
        assert distance is None

    def test_parse_floor(self):
        scraper = CianScraper()

        floor, total = scraper._parse_floor("5/9 этаж")
        assert floor == 5
        assert total == 9

        floor, total = scraper._parse_floor("1/5")
        assert floor == 1
        assert total == 5

    def test_extract_id_from_url(self):
        scraper = CianScraper()
        url = "https://www.cian.ru/rent/flat/123456789/"
        assert scraper._extract_id_from_url(url) == "123456789"

    def test_is_configured_without_cookies(self):
        scraper = CianScraper()
        assert scraper.is_configured() is False

    def test_is_configured_with_cookies(self):
        scraper = CianScraper(cookies=[{"name": "session", "value": "abc"}])
        assert scraper.is_configured() is True


class TestAvitoScraper:
    def test_build_search_url_rent(self):
        scraper = AvitoScraper()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=40000,
        )
        url = scraper.build_search_url(criteria)

        assert "avito.ru" in url
        assert "moskva" in url
        assert "sdam" in url
        assert "pmax=40000" in url

    def test_build_search_url_sale(self):
        scraper = AvitoScraper()
        criteria = SearchCriteria(
            deal_type=DealType.SALE,
            city="Москва",
            price_min=3000000,
        )
        url = scraper.build_search_url(criteria)

        assert "prodam" in url
        assert "pmin=3000000" in url

    def test_parse_price(self):
        scraper = AvitoScraper()
        assert scraper._parse_price("35 000 ₽ в месяц") == 35000
        assert scraper._parse_price("2 500 000 ₽") == 2500000

    def test_parse_title(self):
        scraper = AvitoScraper()

        rooms, area = scraper._parse_title("1-к. квартира, 35 м², 5/9 эт.")
        assert rooms == 1
        assert area == 35.0

        rooms, area = scraper._parse_title("Студия, 25 м²")
        assert rooms == 0
        assert area == 25.0

    def test_extract_id_from_url(self):
        scraper = AvitoScraper()
        url = "https://www.avito.ru/moskva/kvartiry/1-k._kvartira_35_m_59_et._2847593621"
        assert scraper._extract_id_from_url(url) == "2847593621"


class TestYandexRealtyScraper:
    def test_build_search_url_rent(self):
        scraper = YandexRealtyScraper()
        criteria = SearchCriteria(
            deal_type=DealType.RENT,
            city="Москва",
            price_max=60000,
            rooms_min=2,
            rooms_max=3,
        )
        url = scraper.build_search_url(criteria)

        assert "realty.yandex.ru" in url
        assert "snyat" in url
        assert "priceMax=60000" in url

    def test_build_search_url_sale(self):
        scraper = YandexRealtyScraper()
        criteria = SearchCriteria(
            deal_type=DealType.SALE,
            city="Москва",
            not_first_floor=True,
            not_last_floor=True,
        )
        url = scraper.build_search_url(criteria)

        assert "kupit" in url
        assert "floorExceptFirst=YES" in url
        assert "lastFloor=NO" in url

    def test_parse_price(self):
        scraper = YandexRealtyScraper()
        assert scraper._parse_price("50 000 ₽/мес") == 50000
        assert scraper._parse_price("8 000 000 ₽") == 8000000

    def test_parse_title(self):
        scraper = YandexRealtyScraper()

        rooms, area = scraper._parse_title("2-комн. квартира, 55 м²")
        assert rooms == 2
        assert area == 55.0

    def test_parse_floor(self):
        scraper = YandexRealtyScraper()

        floor, total = scraper._parse_floor("7 из 12")
        assert floor == 7
        assert total == 12

    def test_extract_id_from_url(self):
        scraper = YandexRealtyScraper()
        url = "https://realty.yandex.ru/offer/9876543210/"
        assert scraper._extract_id_from_url(url) == "9876543210"
