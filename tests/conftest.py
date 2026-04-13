
import pytest
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from api.client import SpaceXClient

KNOWN_LAUNCH_ID   = "5eb87cd9ffd86e000604b32a"
INVALID_ID        = "000000000000000000000000"
NONEXISTENT_ID    = "not-a-valid-id"

@pytest.fixture(scope="session")
def client():

    c = SpaceXClient()
    yield c
    c.close()


@pytest.fixture(scope="session")
def latest_launch(client):

    r = client.get_latest_launch()
    assert r.status_code == 200, "Не удалось получить последний запуск"
    return r.json()


@pytest.fixture(scope="session")
def all_launches(client):

    r = client.get_all_launches()
    assert r.status_code == 200
    return r.json()


@pytest.fixture(scope="session")
def all_rockets(client):

    r = client.get_all_rockets()
    assert r.status_code == 200
    return r.json()


@pytest.fixture(scope="session")
def all_launchpads(client):

    r = client.get_all_launchpads()
    assert r.status_code == 200
    return r.json()
