"""
Интеграционные тесты — сквозные сценарии взаимодействия эндпоинтов.

Проверяют связность данных между разными ресурсами API:
- ID ракеты из запуска → GET /rockets/{id}
- ID площадки из запуска → GET /launchpads/{id}
- Последний запуск → GET /launches/past (он должен там присутствовать)
"""

import pytest
from utils.helpers import assert_fields_present


class TestCrossResourceIntegration:

    @pytest.mark.positive
    def test_latest_launch_rocket_id_resolves(self, client, latest_launch):
        """ID ракеты из последнего запуска соответствует существующей ракете."""
        rocket_id = latest_launch.get("rocket")
        assert rocket_id is not None, "Поле rocket отсутствует в последнем запуске"
        r = client.get_rocket_by_id(rocket_id)
        assert r.status_code == 200, \
            f"Ракета с ID {rocket_id} из последнего запуска не найдена"

    @pytest.mark.positive
    def test_latest_launch_launchpad_id_resolves(self, client, latest_launch):
        """ID площадки из последнего запуска соответствует существующей площадке."""
        pad_id = latest_launch.get("launchpad")
        assert pad_id is not None
        r = client.get_launchpad_by_id(pad_id)
        assert r.status_code == 200, \
            f"Площадка с ID {pad_id} из последнего запуска не найдена"

    @pytest.mark.positive
    def test_latest_launch_found_in_past(self, client, latest_launch):
        """Последний запуск присутствует в списке /launches/past."""
        latest_id = latest_launch["id"]
        r = client.get_past_launches()
        past_ids = [launch["id"] for launch in r.json()]
        assert latest_id in past_ids, \
            f"Последний запуск (id={latest_id}) не найден в /launches/past"

    @pytest.mark.positive
    def test_launch_by_id_consistent_with_list(self, client, all_launches):
        """GET /launches/{id} возвращает те же данные, что и /launches."""
        if not all_launches:
            pytest.skip("Список запусков пуст")
        first_id = all_launches[0]["id"]
        r = client.get_launch_by_id(first_id)
        assert r.status_code == 200
        detail = r.json()
        list_item = all_launches[0]
        # Ключевые поля должны совпадать
        assert detail["id"] == list_item["id"]
        assert detail["name"] == list_item["name"]
        assert detail["flight_number"] == list_item["flight_number"]

    @pytest.mark.positive
    def test_all_rockets_in_launches_exist(self, client, all_launches):
        """Первые 10 запусков ссылаются на существующие ракеты."""
        sample = all_launches[:10]
        for launch in sample:
            rocket_id = launch.get("rocket")
            if rocket_id:
                r = client.get_rocket_by_id(rocket_id)
                assert r.status_code == 200, \
                    f"Запуск '{launch['name']}' ссылается на несуществующую ракету {rocket_id}"

    @pytest.mark.positive
    def test_query_matches_direct_get(self, client):
        """POST /launches/query с flight_number=1 даёт тот же запуск, что GET /launches/{id}."""
        # Сначала ищем через query
        r_query = client.query_launches({"flight_number": 1})
        assert r_query.status_code == 200
        docs = r_query.json()["docs"]
        assert len(docs) >= 1
        launch_id = docs[0]["id"]

        # Затем получаем напрямую по ID
        r_direct = client.get_launch_by_id(launch_id)
        assert r_direct.status_code == 200
        assert r_direct.json()["flight_number"] == 1
        assert r_direct.json()["id"] == launch_id

    @pytest.mark.positive
    def test_upcoming_launches_not_in_past(self, client):
        """Предстоящие запуски не присутствуют в списке /launches/past."""
        r_up = client.get_upcoming_launches()
        r_past = client.get_past_launches()
        upcoming_ids = {l["id"] for l in r_up.json()}
        past_ids = {l["id"] for l in r_past.json()}
        overlap = upcoming_ids & past_ids
        assert len(overlap) == 0, \
            f"Запуски одновременно в /upcoming и /past: {overlap}"

    @pytest.mark.positive
    def test_total_launches_equals_past_plus_upcoming(self, client):
        """Общий список = past + upcoming (по числу элементов)."""
        total = len(client.get_all_launches().json())
        past  = len(client.get_past_launches().json())
        upc   = len(client.get_upcoming_launches().json())
        assert total == past + upc, \
            f"total={total}, past={past}, upcoming={upc}, сумма={past + upc}"
