from backend.app.core import geocoding
from backend.app.core.geocoding import clean_address, find_coordinates

KYIV_RESULT = {
    "lat": "50.4498465",
    "lon": "30.5230925",
    "address": {"city": "Київ", "borough": "Шевченківський район"},
}


def test_clean_address():
    assert clean_address("вул. Коновальця, 36 (корпус А)") == "вулиця Коновальця, 36"
    assert clean_address("просп. Берестейський, 134") == "проспект Берестейський, 134"


def test_find_coordinates(monkeypatch):
    monkeypatch.setattr(geocoding, "search", lambda address: KYIV_RESULT)

    result = find_coordinates("вул. Хрещатик, 22")

    assert result == {
        "latitude": 50.4498465,
        "longitude": 30.5230925,
        "district": "Шевченківський",
    }


def test_find_coordinates_tries_simple_house_number(monkeypatch):
    asked = []

    def fake_search(address):
        asked.append(address)
        # Only the address without the letter is found
        return KYIV_RESULT if address == "вулиця Хрещатик, 22" else None

    monkeypatch.setattr(geocoding, "search", fake_search)
    monkeypatch.setattr(geocoding.time, "sleep", lambda seconds: None)

    assert find_coordinates("вул. Хрещатик, 22-Б") is not None
    assert asked == ["вулиця Хрещатик, 22-Б", "вулиця Хрещатик, 22"]


def test_find_coordinates_not_found(monkeypatch):
    monkeypatch.setattr(geocoding, "search", lambda address: None)
    monkeypatch.setattr(geocoding.time, "sleep", lambda seconds: None)

    assert find_coordinates("вул. Вигадана, 999") is None
