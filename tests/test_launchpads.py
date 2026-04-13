"""
Тесты для эндпоинтов стартовых площадок SpaceX API v4.

Покрытие:
- GET /launchpads
- GET /launchpads/{id}
"""

import pytest
from api.schemas import LaunchpadSchema
from utils.helpers import assert_fields_present
from tests.conftest import KNOWN_LAUNCHPAD_ID, NONEXISTENT_ID, INVALID_ID


LAUNCHPAD_REQUIRED_FIELDS = [
    "id", "name", "full_name", "status", "locality", "region",
    "latitude", "longitude", "launch_attempts", "launch_successes",
]

# Известные площадки
KSC_LC39A     = "5e9e4502f5090995de566f86"   # Kennedy Space Center
VAFB_SLC4E    = "5e9e4502f509092b78566f87"   # Vandenberg AFB
KWAJALEIN     = "5e9e4501f5090910d4566f83"   # Kwajalein Atoll
BOCA_CHICA    = "5e9e4502f509094188566f88"   # Boca Chica / Starbase


class TestGetAllLaunchpads:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /launchpads возвращает 200."""
        r = client.get_all_launchpads()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returns_list(self, all_launchpads):
        """Ответ является JSON-массивом."""
        assert isinstance(all_launchpads, list)

    @pytest.mark.positive
    def test_list_not_empty(self, all_launchpads):
        """SpaceX использует хотя бы одну площадку."""
        assert len(all_launchpads) > 0

    @pytest.mark.positive
    def test_each_pad_has_required_fields(self, all_launchpads):
        """Каждая площадка содержит обязательные поля."""
        for pad in all_launchpads:
            assert_fields_present(pad, LAUNCHPAD_REQUIRED_FIELDS)

    @pytest.mark.positive
    def test_latitude_in_valid_range(self, all_launchpads):
        """Широта находится в диапазоне [-90, 90]."""
        for pad in all_launchpads:
            lat = pad["latitude"]
            assert -90 <= lat <= 90, f"Широта {lat} вне допустимого диапазона для {pad['name']}"

    @pytest.mark.positive
    def test_longitude_in_valid_range(self, all_launchpads):
        """Долгота находится в диапазоне [-180, 180]."""
        for pad in all_launchpads:
            lon = pad["longitude"]
            assert -180 <= lon <= 180, f"Долгота {lon} вне допустимого диапазона для {pad['name']}"

    @pytest.mark.positive
    def test_launch_successes_not_exceed_attempts(self, all_launchpads):
        """Количество успешных запусков не превышает общее количество."""
        for pad in all_launchpads:
            attempts = pad["launch_attempts"]
            successes = pad["launch_successes"]
            assert successes <= attempts, \
                f"{pad['name']}: successes ({successes}) > attempts ({attempts})"

    @pytest.mark.positive
    def test_status_values_valid(self, all_launchpads):
        """Статус площадки — одно из допустимых значений."""
        allowed = {"active", "inactive", "unknown", "retired", "lost", "under construction"}
        for pad in all_launchpads:
            assert pad["status"] in allowed, \
                f"Неверный статус '{pad['status']}' у площадки {pad['name']}"

    @pytest.mark.positive
    def test_pydantic_schema_valid(self, all_launchpads):
        """Все площадки проходят валидацию Pydantic-схемой."""
        for pad in all_launchpads:
            LaunchpadSchema(**pad)

    @pytest.mark.boundary
    def test_launch_attempts_non_negative(self, all_launchpads):
        """Количество попыток запуска — неотрицательное число."""
        for pad in all_launchpads:
            assert pad["launch_attempts"] >= 0

    @pytest.mark.boundary
    def test_launch_successes_non_negative(self, all_launchpads):
        """Количество успешных запусков — неотрицательное число."""
        for pad in all_launchpads:
            assert pad["launch_successes"] >= 0


class TestGetLaunchpadById:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_valid_id_returns_200(self, client):
        """GET /launchpads/{valid_id} возвращает 200."""
        r = client.get_launchpad_by_id(KSC_LC39A)
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returned_id_matches(self, client):
        """ID в ответе совпадает с запрошенным."""
        r = client.get_launchpad_by_id(KSC_LC39A)
        assert r.json()["id"] == KSC_LC39A

    @pytest.mark.positive
    def test_ksc_lc39a_is_active(self, client):
        """Стартовый комплекс LC-39A на KSC является активным."""
        r = client.get_launchpad_by_id(KSC_LC39A)
        assert r.json()["status"] == "active"

    @pytest.mark.positive
    def test_ksc_is_in_florida(self, client):
        """LC-39A находится во Флориде (регион Florida)."""
        r = client.get_launchpad_by_id(KSC_LC39A)
        data = r.json()
        assert "Florida" in data["region"] or "florida" in data["region"].lower()

    @pytest.mark.negative
    def test_nonexistent_id_returns_404(self, client):
        """GET /launchpads/{nonexistent_id} возвращает 404."""
        r = client.get_launchpad_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    @pytest.mark.negative
    def test_invalid_format_id_returns_error(self, client):
        """GET /launchpads/{invalid} возвращает 400 или 404."""
        r = client.get_launchpad_by_id("not_valid_##")
        assert r.status_code in (400, 404)

    @pytest.mark.boundary
    def test_all_zeros_id_returns_404(self, client):
        """GET /launchpads/000000000000000000000000 возвращает 404."""
        r = client.get_launchpad_by_id(INVALID_ID)
        assert r.status_code == 404


# ── Параметризованные проверки координат ─────────────────────────────────────

@pytest.mark.parametrize("pad_id,expected_region", [
    (KSC_LC39A,  "Florida"),
    (VAFB_SLC4E, "California"),
    (KWAJALEIN,  "Kwajalein Atoll"),
])
def test_launchpad_region(client, pad_id, expected_region):
    """Параметризованная проверка регионов стартовых площадок."""
    r = client.get_launchpad_by_id(pad_id)
    assert r.status_code == 200
    data = r.json()
    assert expected_region in data["region"] or expected_region in data["full_name"], \
        f"Ожидаемый регион '{expected_region}' не найден для площадки {data['name']}"
