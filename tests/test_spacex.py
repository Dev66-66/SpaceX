"""
Автоматизированные тесты SpaceX API v4.
Вариант 19 — Лабораторная работа №4.

Покрытие (32 теста):
  - Позитивные    : 9
  - Негативные    : 6
  - Граничные     : 4
  - Состояния     : 5
  - Параметризов. : 4 (1 метод × 4 набора данных)
  - Интеграцион.  : 4

Фикстуры (client, latest_launch, all_launches, all_rockets,
all_launchpads) определены в conftest.py и доступны автоматически.
"""

import pytest
from api.schemas import LaunchSchema, RocketSchema, LaunchpadSchema

FALCON1_LAUNCH_ID = "5eb87cd9ffd86e000604b32a"   # Запуск Falcon 1 Flight 1
NONEXISTENT_ID    = "aaaaaaaaaaaaaaaaaaaaaaaa"   # Заведомо несуществующий ID


# ══════════════════════════════════════════════════════════════════════
#  1. ПОЗИТИВНЫЕ ТЕСТЫ
# ══════════════════════════════════════════════════════════════════════

class TestPositive:

    def test_latest_launch_returns_200_with_required_fields(self, client):
        """GET /launches/latest возвращает 200 и все обязательные поля."""
        r = client.get_latest_launch()
        assert r.status_code == 200
        data = r.json()
        for field in ["id", "name", "date_utc", "flight_number",
                      "upcoming", "success", "rocket", "launchpad", "links"]:
            assert field in data, f"Отсутствует поле '{field}'"

    def test_latest_launch_pydantic_schema(self, latest_launch):
        """Ответ /launches/latest проходит валидацию Pydantic-схемой LaunchSchema."""
        launch = LaunchSchema(**latest_launch)
        assert launch.flight_number > 0

    def test_latest_launch_response_time(self, client):
        """Время ответа GET /launches/latest не превышает 5 секунд."""
        r = client.get_latest_launch()
        assert r.elapsed.total_seconds() < 5.0

    def test_get_launch_by_valid_id(self, client):
        """GET /launches/{id} с валидным ID возвращает 200 и нужный объект."""
        r = client.get_launch_by_id(FALCON1_LAUNCH_ID)
        assert r.status_code == 200
        assert r.json()["id"] == FALCON1_LAUNCH_ID

    def test_get_rocket_falcon9(self, all_rockets, client):
        """GET /rockets/{id} для Falcon 9 возвращает активную двухступенчатую ракету."""
        falcon9 = next((r for r in all_rockets if r["name"] == "Falcon 9"), None)
        assert falcon9 is not None, "Falcon 9 не найден в списке ракет"
        r = client.get_rocket_by_id(falcon9["id"])
        assert r.status_code == 200
        data = r.json()
        assert data["active"] is True
        assert data["stages"] == 2

    def test_get_rocket_pydantic_schema(self, all_rockets, client):
        """Ответ GET /rockets/{id} проходит валидацию RocketSchema."""
        falcon9 = next((r for r in all_rockets if r["name"] == "Falcon 9"), None)
        assert falcon9 is not None
        r = client.get_rocket_by_id(falcon9["id"])
        RocketSchema(**r.json())

    def test_get_launchpad_active(self, all_launchpads, client):
        """GET /launchpads/{id} для активной площадки возвращает корректные данные."""
        active_pad = next((p for p in all_launchpads if p["status"] == "active"), None)
        assert active_pad is not None, "Нет ни одной активной площадки"
        r = client.get_launchpad_by_id(active_pad["id"])
        assert r.status_code == 200
        assert r.json()["status"] == "active"

    def test_get_launchpad_pydantic_schema(self, all_launchpads, client):
        """Ответ GET /launchpads/{id} проходит валидацию LaunchpadSchema."""
        r = client.get_launchpad_by_id(all_launchpads[0]["id"])
        LaunchpadSchema(**r.json())

    def test_query_launches_filter_by_success(self, client):
        """POST /launches/query с {success: true} возвращает только успешные запуски."""
        r = client.query_launches({"success": True}, {"limit": 5})
        assert r.status_code == 200
        data = r.json()
        assert "docs" in data
        for doc in data["docs"]:
            assert doc["success"] is True


# ══════════════════════════════════════════════════════════════════════
#  2. НЕГАТИВНЫЕ ТЕСТЫ
# ══════════════════════════════════════════════════════════════════════

class TestNegative:

    def test_launch_nonexistent_id_returns_404(self, client):
        """GET /launches/{id} с несуществующим ID возвращает 404."""
        r = client.get_launch_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    def test_launch_invalid_id_format_returns_error(self, client):
        """GET /launches/{id} с невалидным форматом ID возвращает 400 или 404."""
        r = client.get_launch_by_id("not-a-valid-objectid!!")
        assert r.status_code in (400, 404)

    def test_rocket_nonexistent_id_returns_404(self, client):
        """GET /rockets/{id} с несуществующим ID возвращает 404."""
        r = client.get_rocket_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    def test_launchpad_nonexistent_id_returns_404(self, client):
        """GET /launchpads/{id} с несуществующим ID возвращает 404."""
        r = client.get_launchpad_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    def test_query_page_beyond_total_returns_empty_docs(self, client):
        """POST /launches/query с номером страницы за пределами возвращает пустой docs."""
        r = client.query_launches({}, {"page": 9999, "limit": 10})
        assert r.status_code == 200
        assert r.json()["docs"] == []

    def test_query_returns_pagination_metadata(self, client):
        """POST /launches/query возвращает метаданные пагинации."""
        r = client.query_launches({}, {"limit": 5})
        assert r.status_code == 200
        for field in ["docs", "totalDocs", "limit", "page", "totalPages"]:
            assert field in r.json(), f"Отсутствует поле пагинации '{field}'"


# ══════════════════════════════════════════════════════════════════════
#  3. ГРАНИЧНЫЕ ЗНАЧЕНИЯ
# ══════════════════════════════════════════════════════════════════════

class TestBoundary:

    def test_flight_number_is_positive(self, latest_launch):
        """flight_number последнего запуска >= 1 (нижняя граница)."""
        assert latest_launch["flight_number"] >= 1

    def test_rocket_success_rate_within_0_100(self, all_rockets):
        """success_rate_pct всех ракет находится в допустимом диапазоне [0, 100]."""
        for rocket in all_rockets:
            rate = rocket["success_rate_pct"]
            assert 0 <= rate <= 100, \
                f"success_rate_pct={rate} вне [0, 100] для ракеты {rocket['name']}"

    def test_launchpad_coordinates_in_valid_range(self, all_launchpads):
        """Координаты всех площадок: широта [-90, 90], долгота [-180, 180]."""
        for pad in all_launchpads:
            assert -90 <= pad["latitude"] <= 90, \
                f"Широта {pad['latitude']} вне диапазона для {pad['name']}"
            assert -180 <= pad["longitude"] <= 180, \
                f"Долгота {pad['longitude']} вне диапазона для {pad['name']}"

    def test_launchpad_successes_not_exceed_attempts(self, all_launchpads):
        """Количество успешных запусков с площадки не превышает общее число попыток."""
        for pad in all_launchpads:
            assert pad["launch_successes"] <= pad["launch_attempts"], \
                f"{pad['name']}: successes ({pad['launch_successes']}) > " \
                f"attempts ({pad['launch_attempts']})"


# ══════════════════════════════════════════════════════════════════════
#  4. ТЕСТЫ СОСТОЯНИЙ
# ══════════════════════════════════════════════════════════════════════

class TestStates:

    def test_past_launches_all_have_upcoming_false(self, client):
        """Все запуски из /launches/past имеют upcoming=False."""
        r = client.get_past_launches()
        assert r.status_code == 200
        for launch in r.json():
            assert launch["upcoming"] is False, \
                f"Запуск '{launch['name']}' в /past имеет upcoming=True"

    def test_upcoming_launches_all_have_success_none(self, client):
        """Предстоящие запуски имеют upcoming=True и success=None."""
        r = client.get_upcoming_launches()
        assert r.status_code == 200
        for launch in r.json():
            assert launch["upcoming"] is True
            assert launch["success"] is None, \
                f"Предстоящий запуск '{launch['name']}' имеет success={launch['success']}"

    def test_query_limit_controls_result_count(self, client):
        """POST /launches/query с limit=3 возвращает не более 3 документов."""
        r = client.query_launches({}, {"limit": 3})
        assert r.status_code == 200
        assert len(r.json()["docs"]) <= 3

    def test_all_launches_ids_unique(self, all_launches):
        """ID запусков уникальны среди всех запусков."""
        ids = [l["id"] for l in all_launches]
        assert len(ids) == len(set(ids)), "Обнаружены дублирующиеся ID запусков"

    def test_all_launches_count_exceeds_100(self, all_launches):
        """SpaceX выполнил более 100 запусков — список не должен быть пустым."""
        assert len(all_launches) > 100


# ══════════════════════════════════════════════════════════════════════
#  5. ПАРАМЕТРИЗОВАННЫЕ ТЕСТЫ
# ══════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("rocket_name,expected_active", [
    ("Falcon 1",     False),
    ("Falcon 9",     True),
    ("Falcon Heavy", True),
    ("Starship",     False),
])
def test_rocket_by_name(all_rockets, client, rocket_name, expected_active):
    """
    Параметризованная проверка ракет по имени:
    находим актуальный ID через /rockets и проверяем статус активности.
    """
    rocket = next((r for r in all_rockets if r["name"] == rocket_name), None)
    assert rocket is not None, f"Ракета '{rocket_name}' не найдена в списке"
    r = client.get_rocket_by_id(rocket["id"])
    assert r.status_code == 200
    assert r.json()["active"] is expected_active, \
        f"Ожидали active={expected_active} для {rocket_name}"


# ══════════════════════════════════════════════════════════════════════
#  6. ИНТЕГРАЦИОННЫЕ ТЕСТЫ
# ══════════════════════════════════════════════════════════════════════

class TestIntegration:

    def test_latest_launch_rocket_resolves(self, client, latest_launch):
        """ID ракеты из /launches/latest разрешается в /rockets/{id}."""
        rocket_id = latest_launch["rocket"]
        r = client.get_rocket_by_id(rocket_id)
        assert r.status_code == 200, \
            f"Ракета с ID {rocket_id} из последнего запуска не найдена в /rockets"

    def test_latest_launch_launchpad_resolves(self, client, latest_launch):
        """ID площадки из /launches/latest разрешается в /launchpads/{id}."""
        pad_id = latest_launch["launchpad"]
        r = client.get_launchpad_by_id(pad_id)
        assert r.status_code == 200, \
            f"Площадка с ID {pad_id} из последнего запуска не найдена в /launchpads"

    def test_latest_launch_is_in_past(self, client, latest_launch):
        """Последний запуск присутствует в списке /launches/past."""
        latest_id = latest_launch["id"]
        r = client.get_past_launches()
        past_ids = {l["id"] for l in r.json()}
        assert latest_id in past_ids, \
            f"Последний запуск (id={latest_id}) не найден в /launches/past"

    def test_total_launches_equals_past_plus_upcoming(self, client):
        """Общий список запусков = прошедшие + предстоящие."""
        total    = len(client.get_all_launches().json())
        past     = len(client.get_past_launches().json())
        upcoming = len(client.get_upcoming_launches().json())
        assert total == past + upcoming, \
            f"total={total} != past({past}) + upcoming({upcoming})"
