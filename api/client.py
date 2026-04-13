import requests
from typing import Any, Optional
from utils.logger import get_logger, log_request, log_response

BASE_URL = "https://api.spacexdata.com/v4"
DEFAULT_TIMEOUT = 15


class SpaceXClient:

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
        response = self.session.request(method, url, timeout=self.timeout, **kwargs)
        log_response(self.logger, response)
        return response

    def get_latest_launch(self) -> requests.Response:
        return self._request("GET", "/launches/latest")

    def get_all_launches(self) -> requests.Response:
        return self._request("GET", "/launches")

    def get_launch_by_id(self, launch_id: str) -> requests.Response:
        return self._request("GET", f"/launches/{launch_id}")

    def get_past_launches(self) -> requests.Response:
        return self._request("GET", "/launches/past")

    def get_upcoming_launches(self) -> requests.Response:
        return self._request("GET", "/launches/upcoming")

    def query_launches(self, query: dict, options: Optional[dict] = None) -> requests.Response:
        body = {"query": query}
        if options:
            body["options"] = options
        return self._request("POST", "/launches/query", json=body)

    def get_all_rockets(self) -> requests.Response:
        return self._request("GET", "/rockets")

    def get_rocket_by_id(self, rocket_id: str) -> requests.Response:
        return self._request("GET", f"/rockets/{rocket_id}")

    def get_all_launchpads(self) -> requests.Response:
        return self._request("GET", "/launchpads")

    def get_launchpad_by_id(self, launchpad_id: str) -> requests.Response:
        return self._request("GET", f"/launchpads/{launchpad_id}")

    def get_all_payloads(self) -> requests.Response:
        return self._request("GET", "/payloads")

    def get_payload_by_id(self, payload_id: str) -> requests.Response:
        return self._request("GET", f"/payloads/{payload_id}")

    def get_all_crew(self) -> requests.Response:
        return self._request("GET", "/crew")

    def get_crew_by_id(self, crew_id: str) -> requests.Response:
        return self._request("GET", f"/crew/{crew_id}")

    def get_company_info(self) -> requests.Response:
        return self._request("GET", "/company")

    def close(self):
        self.session.close()
