"""HTTP-клиент для SpaceX API v4."""

import requests
from typing import Any, Optional
from utils.logger import get_logger, log_request, log_response

BASE_URL = "https://api.spacexdata.com/v4"
DEFAULT_TIMEOUT = 15  # секунды


class SpaceXClient:
    """
    Клиент для работы с SpaceX API v4.
    Инкапсулирует HTTP-запросы, логирование и базовую обработку ошибок.
    """

    def __init__(self, base_url: str = BASE_URL, timeout: int = DEFAULT_TIMEOUT):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })
        self.logger = get_logger("SpaceXClient")

    def _request(self, method: str, path: str, **kwargs) -> requests.Response:
        url = f"{self.base_url}{path}"
        log_request(self.logger, method, url, **kwargs)
        response = self.session.request(
            method, url, timeout=self.timeout, **kwargs
        )
        log_response(self.logger, response)
        return response

    # ── Launches ──────────────────────────────────────────────────────────

    def get_latest_launch(self) -> requests.Response:
        """GET /launches/latest — последний запуск."""
        return self._request("GET", "/launches/latest")

    def get_all_launches(self) -> requests.Response:
        """GET /launches — все запуски."""
        return self._request("GET", "/launches")

    def get_launch_by_id(self, launch_id: str) -> requests.Response:
        """GET /launches/{id} — запуск по ID."""
        return self._request("GET", f"/launches/{launch_id}")

    def get_past_launches(self) -> requests.Response:
        """GET /launches/past — прошедшие запуски."""
        return self._request("GET", "/launches/past")

    def get_upcoming_launches(self) -> requests.Response:
        """GET /launches/upcoming — предстоящие запуски."""
        return self._request("GET", "/launches/upcoming")

    def query_launches(self, query: dict, options: Optional[dict] = None) -> requests.Response:
        """POST /launches/query — запрос с фильтрацией."""
        body = {"query": query}
        if options:
            body["options"] = options
        return self._request("POST", "/launches/query", json=body)

    # ── Rockets ───────────────────────────────────────────────────────────

    def get_all_rockets(self) -> requests.Response:
        """GET /rockets — все ракеты."""
        return self._request("GET", "/rockets")

    def get_rocket_by_id(self, rocket_id: str) -> requests.Response:
        """GET /rockets/{id} — ракета по ID."""
        return self._request("GET", f"/rockets/{rocket_id}")

    # ── Launchpads ────────────────────────────────────────────────────────

    def get_all_launchpads(self) -> requests.Response:
        """GET /launchpads — все площадки."""
        return self._request("GET", "/launchpads")

    def get_launchpad_by_id(self, launchpad_id: str) -> requests.Response:
        """GET /launchpads/{id} — площадка по ID."""
        return self._request("GET", f"/launchpads/{launchpad_id}")

    # ── Payloads ──────────────────────────────────────────────────────────

    def get_all_payloads(self) -> requests.Response:
        """GET /payloads — все полезные нагрузки."""
        return self._request("GET", "/payloads")

    def get_payload_by_id(self, payload_id: str) -> requests.Response:
        """GET /payloads/{id} — нагрузка по ID."""
        return self._request("GET", f"/payloads/{payload_id}")

    # ── Crew ──────────────────────────────────────────────────────────────

    def get_all_crew(self) -> requests.Response:
        """GET /crew — все члены экипажа."""
        return self._request("GET", "/crew")

    def get_crew_by_id(self, crew_id: str) -> requests.Response:
        """GET /crew/{id} — член экипажа по ID."""
        return self._request("GET", f"/crew/{crew_id}")

    # ── Company ───────────────────────────────────────────────────────────

    def get_company_info(self) -> requests.Response:
        """GET /company — информация о SpaceX."""
        return self._request("GET", "/company")

    def close(self):
        self.session.close()
