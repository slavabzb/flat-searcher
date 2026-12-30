from app.scrapers.base import BaseScraper
from app.scrapers.cian import CianScraper
from app.scrapers.avito import AvitoScraper
from app.scrapers.yandex_realty import YandexRealtyScraper

SCRAPERS: dict[str, type[BaseScraper]] = {
    "cian": CianScraper,
    "avito": AvitoScraper,
    "yandex": YandexRealtyScraper,
}

__all__ = ["BaseScraper", "CianScraper", "AvitoScraper", "YandexRealtyScraper", "SCRAPERS"]
