"""
Тесты для эндпоинтов ракет SpaceX API v4.

Покрытие:
- GET /rockets
- GET /rockets/{id}
"""

import pytest
from api.schemas import RocketSchema
from utils.helpers import assert_fields_present
from tests.conftest import KNOWN_ROCKET_ID, NONEXISTENT_ID, INVALID_ID


ROCKET_REQUIRED_FIELDS = [
    "id", "name", "type", "active", "stages", "boosters",
    "cost_per_launch", "success_rate_pct", "first_flight",
    "country", "company", "description",
]

# Известные SpaceX ракеты и их ID
FALCON_1_ID   = "5e9d0d95aca009dc851f4557"
FALCON_9_ID   = "5e9d0d95aca009dc851f4558"
FALCON_HEAVY  = "5e9d0d95aca009dc851f4559"
STARSHIP_ID   = "5e9d0d96aca009dc851f455c"  # BFR/Starship


class TestGetAllRockets:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /rockets возвращает 200 OK."""
        r = client.get_all_rockets()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returns_list(self, all_rockets):
        """Ответ является JSON-массивом."""
        assert isinstance(all_rockets, list)

    @pytest.mark.positive
    def test_list_not_empty(self, all_rockets):
        """У SpaceX есть минимум одна ракета."""
        assert len(all_rockets) > 0

    @pytest.mark.positive
    def test_each_rocket_has_required_fields(self, all_rockets):
        """Каждая ракета содержит обязательные поля."""
        for rocket in all_rockets:
            assert_fields_present(rocket, ROCKET_REQUIRED_FIELDS)

    @pytest.mark.positive
    def test_rocket_ids_are_unique(self, all_rockets):
        """ID ракет уникальны."""
        ids = [r["id"] for r in all_rockets]
        assert len(ids) == len(set(ids))

    @pytest.mark.positive
    def test_stages_is_positive_int(self, all_rockets):
        """Количество ступеней — положительное целое число."""
        for rocket in all_rockets:
            assert isinstance(rocket["stages"], int)
            assert rocket["stages"] > 0

    @pytest.mark.positive
    def test_cost_per_launch_is_non_negative(self, all_rockets):
        """Стоимость запуска — неотрицательное число."""
        for rocket in all_rockets:
            assert rocket["cost_per_launch"] >= 0

    @pytest.mark.positive
    def test_success_rate_in_valid_range(self, all_rockets):
        """Процент успешности запусков от 0 до 100."""
        for rocket in all_rockets:
            rate = rocket["success_rate_pct"]
            assert 0 <= rate <= 100, f"success_rate_pct={rate} вне диапазона [0, 100]"

    @pytest.mark.positive
    def test_active_is_bool(self, all_rockets):
        """Поле active — булево значение."""
        for rocket in all_rockets:
            assert isinstance(rocket["active"], bool)

    @pytest.mark.positive
    def test_pydantic_schema_validation(self, all_rockets):
        """Все ракеты проходят валидацию Pydantic-схемой."""
        for rocket in all_rockets:
            RocketSchema(**rocket)

    @pytest.mark.positive
    def test_known_falcon9_present(self, all_rockets):
        """Falcon 9 присутствует в списке ракет."""
        names = [r["name"] for r in all_rockets]
        assert any("Falcon 9" in name for name in names)

    @pytest.mark.positive
    def test_response_time_acceptable(self, client):
        """Время ответа не превышает 10 секунд (список ракет небольшой)."""
        r = client.get_all_rockets()
        assert r.elapsed.total_seconds() < 10.0


class TestGetRocketById:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_valid_id_returns_200(self, client):
        """GET /rockets/{valid_id} возвращает 200."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returned_id_matches(self, client):
        """ID в ответе совпадает с запрошенным."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        assert r.json()["id"] == FALCON_9_ID

    @pytest.mark.positive
    def test_falcon9_name_correct(self, client):
        """Ракета с известным ID — Falcon 9."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        data = r.json()
        assert "Falcon 9" in data["name"]

    @pytest.mark.positive
    def test_falcon9_is_active(self, client):
        """Falcon 9 является активной ракетой."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        assert r.json()["active"] is True

    @pytest.mark.positive
    def test_falcon9_has_2_stages(self, client):
        """Falcon 9 — двухступенчатая ракета."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        assert r.json()["stages"] == 2

    @pytest.mark.positive
    def test_falcon1_is_inactive(self, client):
        """Falcon 1 является неактивной (устаревшей) ракетой."""
        r = client.get_rocket_by_id(FALCON_1_ID)
        assert r.json()["active"] is False

    @pytest.mark.negative
    def test_nonexistent_id_returns_404(self, client):
        """GET /rockets/{nonexistent_id} возвращает 404."""
        r = client.get_rocket_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    @pytest.mark.negative
    def test_invalid_format_id(self, client):
        """GET /rockets/{invalid_format} возвращает 400 или 404."""
        r = client.get_rocket_by_id("invalid-id-format!!")
        assert r.status_code in (400, 404)

    @pytest.mark.boundary
    def test_all_zeros_id_returns_404(self, client):
        """GET /rockets/000000000000000000000000 возвращает 404."""
        r = client.get_rocket_by_id(INVALID_ID)
        assert r.status_code == 404

    @pytest.mark.boundary
    def test_rocket_payload_weights_non_empty(self, client):
        """Falcon 9 имеет непустой список payload_weights."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        pw = r.json().get("payload_weights", [])
        assert len(pw) > 0

    @pytest.mark.boundary
    def test_rocket_payload_weights_kg_positive(self, client):
        """Все веса полезной нагрузки Falcon 9 — положительные числа."""
        r = client.get_rocket_by_id(FALCON_9_ID)
        for pw in r.json().get("payload_weights", []):
            assert pw["kg"] > 0


# ── Параметризованные тесты ───────────────────────────────────────────────────

@pytest.mark.parametrize("rocket_id,expected_name", [
    (FALCON_1_ID,  "Falcon 1"),
    (FALCON_9_ID,  "Falcon 9"),
    (FALCON_HEAVY, "Falcon Heavy"),
    (STARSHIP_ID,  "Starship"),
])
def test_rocket_names_by_id(client, rocket_id, expected_name):
    """Параметризованная проверка названий ракет по известным ID."""
    r = client.get_rocket_by_id(rocket_id)
    assert r.status_code == 200
    assert expected_name in r.json()["name"]
