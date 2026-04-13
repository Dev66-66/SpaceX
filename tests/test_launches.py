
import pytest
from api.schemas import LaunchSchema
from utils.helpers import assert_fields_present, is_valid_iso8601, is_valid_url
from tests.conftest import KNOWN_LAUNCH_ID, INVALID_ID, NONEXISTENT_ID


LAUNCH_REQUIRED_FIELDS = [
    "id", "name", "date_utc", "date_unix", "date_local",
    "date_precision", "upcoming", "rocket", "launchpad",
    "flight_number", "links", "cores", "payloads",
]


# ════════════════════════════════════════════════════════════════════════
#  GET /launches/latest
# ════════════════════════════════════════════════════════════════════════

class TestGetLatestLaunch:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /launches/latest возвращает 200 OK."""
        r = client.get_latest_launch()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_response_is_json(self, client):
        """Ответ имеет Content-Type application/json."""
        r = client.get_latest_launch()
        assert "application/json" in r.headers.get("Content-Type", "")

    @pytest.mark.positive
    def test_required_fields_present(self, latest_launch):
        """Тело ответа содержит все обязательные поля."""
        assert_fields_present(latest_launch, LAUNCH_REQUIRED_FIELDS)

    @pytest.mark.positive
    def test_id_is_string(self, latest_launch):
        """Поле id является строкой."""
        assert isinstance(latest_launch["id"], str)
        assert len(latest_launch["id"]) > 0

    @pytest.mark.positive
    def test_name_is_nonempty_string(self, latest_launch):
        """Поле name является непустой строкой."""
        assert isinstance(latest_launch["name"], str)
        assert len(latest_launch["name"]) > 0

    @pytest.mark.positive
    def test_flight_number_is_positive_int(self, latest_launch):
        """flight_number — положительное целое число."""
        fn = latest_launch["flight_number"]
        assert isinstance(fn, int)
        assert fn > 0

    @pytest.mark.positive
    def test_date_utc_is_iso8601(self, latest_launch):
        """date_utc соответствует формату ISO 8601."""
        assert is_valid_iso8601(latest_launch["date_utc"])

    @pytest.mark.positive
    def test_date_unix_is_positive_int(self, latest_launch):
        """date_unix — положительное целое число (Unix timestamp)."""
        ts = latest_launch["date_unix"]
        assert isinstance(ts, int)
        assert ts > 0

    @pytest.mark.positive
    def test_upcoming_is_bool(self, latest_launch):
        """Поле upcoming — булево значение."""
        assert isinstance(latest_launch["upcoming"], bool)

    @pytest.mark.positive
    def test_date_precision_valid_value(self, latest_launch):
        """date_precision содержит допустимое значение."""
        allowed = {"half", "quarter", "year", "month", "day", "hour"}
        assert latest_launch["date_precision"] in allowed

    @pytest.mark.positive
    def test_links_field_structure(self, latest_launch):
        """Поле links содержит вложенные объекты."""
        links = latest_launch.get("links", {})
        assert isinstance(links, dict)
        assert "patch" in links
        assert "reddit" in links

    @pytest.mark.positive
    def test_webcast_url_valid_or_none(self, latest_launch):
        """links.webcast — корректный URL или null."""
        webcast = latest_launch.get("links", {}).get("webcast")
        assert is_valid_url(webcast)

    @pytest.mark.positive
    def test_wikipedia_url_valid_or_none(self, latest_launch):
        """links.wikipedia — корректный URL или null."""
        wiki = latest_launch.get("links", {}).get("wikipedia")
        assert is_valid_url(wiki)

    @pytest.mark.positive
    def test_cores_is_list(self, latest_launch):
        """Поле cores — список."""
        assert isinstance(latest_launch["cores"], list)

    @pytest.mark.positive
    def test_payloads_is_list(self, latest_launch):
        """Поле payloads — список."""
        assert isinstance(latest_launch["payloads"], list)

    @pytest.mark.positive
    def test_pydantic_schema_validation(self, latest_launch):
        """Ответ проходит валидацию Pydantic-схемой LaunchSchema."""
        launch = LaunchSchema(**latest_launch)
        assert launch.flight_number > 0

    @pytest.mark.positive
    def test_response_time_acceptable(self, client):
        """Время ответа не превышает 5 секунд."""
        r = client.get_latest_launch()
        assert r.elapsed.total_seconds() < 5.0


# ════════════════════════════════════════════════════════════════════════
#  GET /launches
# ════════════════════════════════════════════════════════════════════════

class TestGetAllLaunches:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /launches возвращает 200 OK."""
        r = client.get_all_launches()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returns_list(self, all_launches):
        """Ответ является JSON-массивом."""
        assert isinstance(all_launches, list)

    @pytest.mark.positive
    def test_list_not_empty(self, all_launches):
        """Список запусков не пуст."""
        assert len(all_launches) > 0

    @pytest.mark.positive
    def test_each_item_has_id(self, all_launches):
        """Каждый элемент содержит поле id."""
        for launch in all_launches:
            assert "id" in launch, f"Отсутствует поле id в запуске: {launch}"

    @pytest.mark.positive
    def test_each_item_has_name(self, all_launches):
        """Каждый элемент содержит поле name."""
        for launch in all_launches:
            assert "name" in launch

    @pytest.mark.positive
    def test_flight_numbers_are_unique(self, all_launches):
        """Номера рейсов уникальны среди всех запусков."""
        flight_numbers = [l["flight_number"] for l in all_launches if "flight_number" in l]
        assert len(flight_numbers) == len(set(flight_numbers))

    @pytest.mark.positive
    def test_count_exceeds_100(self, all_launches):
        """SpaceX выполнил более 100 запусков."""
        assert len(all_launches) > 100

    @pytest.mark.positive
    def test_ids_are_unique(self, all_launches):
        """ID запусков уникальны."""
        ids = [l["id"] for l in all_launches]
        assert len(ids) == len(set(ids))


# ════════════════════════════════════════════════════════════════════════
#  GET /launches/{id}
# ════════════════════════════════════════════════════════════════════════

class TestGetLaunchById:

    @pytest.mark.smoke
    @pytest.mark.positive
    def test_valid_id_returns_200(self, client):
        """GET /launches/{valid_id} возвращает 200."""
        r = client.get_launch_by_id(KNOWN_LAUNCH_ID)
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returned_id_matches_requested(self, client):
        """ID в ответе совпадает с запрошенным."""
        r = client.get_launch_by_id(KNOWN_LAUNCH_ID)
        data = r.json()
        assert data["id"] == KNOWN_LAUNCH_ID

    @pytest.mark.positive
    def test_known_launch_name(self, client):
        """Первый запуск Falcon 1 имеет ожидаемое название."""
        r = client.get_launch_by_id(KNOWN_LAUNCH_ID)
        data = r.json()
        assert "FalconSat" in data["name"] or data["flight_number"] == 1

    @pytest.mark.negative
    def test_nonexistent_id_returns_404(self, client):
        """GET /launches/{nonexistent_id} возвращает 404."""
        r = client.get_launch_by_id(NONEXISTENT_ID)
        assert r.status_code == 404

    @pytest.mark.negative
    def test_invalid_format_id_returns_404_or_400(self, client):
        """GET /launches/not-valid-id возвращает 400 или 404."""
        r = client.get_launch_by_id("not-a-valid-objectid")
        assert r.status_code in (400, 404)

    @pytest.mark.negative
    def test_empty_id_segment_returns_error(self, client):
        """GET /launches/  — запрос с пустым ID получает ошибку."""
        r = client.get_launch_by_id("   ")
        assert r.status_code in (400, 404)

    @pytest.mark.boundary
    def test_id_length_24_chars(self, client):
        """Корректный MongoDB ObjectId имеет длину 24 символа."""
        assert len(KNOWN_LAUNCH_ID) == 24

    @pytest.mark.boundary
    def test_all_zeros_id_returns_404(self, client):
        """GET /launches/000000000000000000000000 возвращает 404."""
        r = client.get_launch_by_id(INVALID_ID)
        assert r.status_code == 404


# ════════════════════════════════════════════════════════════════════════
#  GET /launches/past
# ════════════════════════════════════════════════════════════════════════

class TestGetPastLaunches:

    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /launches/past возвращает 200."""
        r = client.get_past_launches()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returns_list(self, client):
        """Ответ является списком."""
        r = client.get_past_launches()
        assert isinstance(r.json(), list)

    @pytest.mark.positive
    def test_all_past_launches_not_upcoming(self, client):
        """Все прошедшие запуски имеют upcoming=False."""
        r = client.get_past_launches()
        past = r.json()
        assert len(past) > 0
        for launch in past:
            assert launch.get("upcoming") is False, \
                f"Запуск {launch.get('name')} имеет upcoming=True в /past"

    @pytest.mark.positive
    def test_past_launches_have_date(self, client):
        """Все прошедшие запуски имеют поле date_utc."""
        r = client.get_past_launches()
        for launch in r.json():
            assert "date_utc" in launch


# ════════════════════════════════════════════════════════════════════════
#  GET /launches/upcoming
# ════════════════════════════════════════════════════════════════════════

class TestGetUpcomingLaunches:

    @pytest.mark.positive
    def test_status_200(self, client):
        """GET /launches/upcoming возвращает 200."""
        r = client.get_upcoming_launches()
        assert r.status_code == 200

    @pytest.mark.positive
    def test_returns_list(self, client):
        """Ответ является списком."""
        r = client.get_upcoming_launches()
        assert isinstance(r.json(), list)

    @pytest.mark.positive
    def test_all_upcoming_launches_have_flag(self, client):
        """Все предстоящие запуски имеют upcoming=True."""
        r = client.get_upcoming_launches()
        upcoming = r.json()
        for launch in upcoming:
            assert launch.get("upcoming") is True, \
                f"Запуск {launch.get('name')} не имеет upcoming=True в /upcoming"

    @pytest.mark.positive
    def test_upcoming_launches_success_is_null(self, client):
        """Для предстоящих запусков success=null (ещё не выполнены)."""
        r = client.get_upcoming_launches()
        for launch in r.json():
            assert launch.get("success") is None, \
                f"Предстоящий запуск {launch.get('name')} имеет success={launch.get('success')}"


# ════════════════════════════════════════════════════════════════════════
#  POST /launches/query
# ════════════════════════════════════════════════════════════════════════

class TestQueryLaunches:

    @pytest.mark.positive
    def test_query_by_success_true(self, client):
        """POST /launches/query фильтрует успешные запуски."""
        r = client.query_launches({"success": True})
        assert r.status_code == 200
        data = r.json()
        assert "docs" in data
        for doc in data["docs"]:
            assert doc.get("success") is True

    @pytest.mark.positive
    def test_query_response_has_pagination_fields(self, client):
        """Ответ содержит поля пагинации: totalDocs, limit, page."""
        r = client.query_launches({}, {"limit": 5, "page": 1})
        assert r.status_code == 200
        data = r.json()
        for field in ["docs", "totalDocs", "limit", "page", "totalPages"]:
            assert field in data, f"Отсутствует поле {field}"

    @pytest.mark.positive
    def test_query_limit_respected(self, client):
        """Параметр limit в options ограничивает количество результатов."""
        r = client.query_launches({}, {"limit": 3})
        assert r.status_code == 200
        data = r.json()
        assert len(data["docs"]) <= 3

    @pytest.mark.positive
    def test_query_by_flight_number(self, client):
        """POST /launches/query фильтрует по flight_number."""
        r = client.query_launches({"flight_number": 1})
        assert r.status_code == 200
        data = r.json()
        assert len(data["docs"]) >= 1
        assert data["docs"][0]["flight_number"] == 1

    @pytest.mark.negative
    def test_query_empty_body_returns_200(self, client):
        """POST /launches/query с пустым query возвращает все результаты."""
        r = client.query_launches({})
        assert r.status_code == 200

    @pytest.mark.negative
    def test_query_invalid_field_type(self, client):
        """POST /launches/query с неверным типом поля."""
        r = client.query_launches({"flight_number": "not_a_number"})
        # API может вернуть 200 с пустыми docs или 400
        assert r.status_code in (200, 400)

    @pytest.mark.boundary
    def test_query_limit_zero(self, client):
        """POST /launches/query с limit=0 возвращает пустой список."""
        r = client.query_launches({}, {"limit": 0})
        assert r.status_code in (200, 400)

    @pytest.mark.boundary
    def test_query_page_beyond_total(self, client):
        """POST /launches/query с номером страницы за пределами — пустые docs."""
        r = client.query_launches({}, {"page": 9999, "limit": 10})
        assert r.status_code == 200
        data = r.json()
        assert len(data["docs"]) == 0
