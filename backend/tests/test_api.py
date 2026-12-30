"""Tests for API endpoints."""
import json


class TestHealthCheck:
    def test_health_check(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestSitesAPI:
    def test_list_sites(self, client):
        response = client.get("/api/sites/")
        assert response.status_code == 200
        sites = response.json()
        assert len(sites) == 3
        site_names = [s["site"] for s in sites]
        assert "cian" in site_names
        assert "avito" in site_names
        assert "yandex" in site_names

    def test_get_site(self, client):
        response = client.get("/api/sites/cian")
        assert response.status_code == 200
        site = response.json()
        assert site["site"] == "cian"
        assert site["has_cookies"] is False

    def test_get_unknown_site(self, client):
        response = client.get("/api/sites/unknown")
        assert response.status_code == 404

    def test_update_cookies(self, client):
        cookies = [{"name": "session", "value": "abc123", "domain": ".cian.ru"}]
        response = client.put("/api/sites/cian/cookies", json={"cookies": cookies})
        assert response.status_code == 200

        # Verify cookies were saved
        response = client.get("/api/sites/cian")
        assert response.json()["has_cookies"] is True

    def test_delete_cookies(self, client):
        # First add cookies
        cookies = [{"name": "session", "value": "abc123", "domain": ".cian.ru"}]
        client.put("/api/sites/cian/cookies", json={"cookies": cookies})

        # Then delete
        response = client.delete("/api/sites/cian/cookies")
        assert response.status_code == 200

        # Verify deleted
        response = client.get("/api/sites/cian")
        assert response.json()["has_cookies"] is False


class TestSearchAPI:
    def test_list_searches_empty(self, client):
        response = client.get("/api/search/")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_search(self, client):
        search_data = {
            "criteria": {
                "deal_type": "rent",
                "city": "Москва",
                "districts": [],
                "metro_stations": [],
                "price_max": 50000,
                "rooms_min": 1,
                "rooms_max": 2,
                "not_first_floor": True,
                "not_last_floor": False,
                "sites": ["cian"],
            },
            "ranking_weights": {
                "price": 1.0,
                "area": 0.8,
                "metro_distance": 0.8,
                "floor": 0.5,
                "photos_count": 0.3,
            },
        }
        response = client.post("/api/search/", json=search_data)
        assert response.status_code == 200
        result = response.json()
        assert result["id"] == 1
        assert result["status"] == "pending"

    def test_get_search(self, client):
        # Create a search first
        search_data = {
            "criteria": {
                "deal_type": "rent",
                "city": "Москва",
                "districts": [],
                "metro_stations": [],
                "not_first_floor": False,
                "not_last_floor": False,
                "sites": ["cian"],
            },
            "ranking_weights": {
                "price": 1.0,
                "area": 0.5,
                "metro_distance": 0.8,
                "floor": 0.3,
                "photos_count": 0.2,
            },
        }
        create_response = client.post("/api/search/", json=search_data)
        search_id = create_response.json()["id"]

        # Get it
        response = client.get(f"/api/search/{search_id}")
        assert response.status_code == 200
        assert response.json()["id"] == search_id

    def test_get_nonexistent_search(self, client):
        response = client.get("/api/search/999")
        assert response.status_code == 404


class TestRankingAPI:
    def test_get_presets(self, client):
        response = client.get("/api/ranking/presets")
        assert response.status_code == 200
        presets = response.json()
        assert len(presets) >= 3
        preset_names = [p["name"] for p in presets]
        assert "balanced" in preset_names
        assert "budget" in preset_names
        assert "location" in preset_names

    def test_get_preset_by_name(self, client):
        response = client.get("/api/ranking/presets/budget")
        assert response.status_code == 200
        preset = response.json()
        assert preset["name"] == "budget"
        assert preset["weights"]["price"] > preset["weights"]["area"]
