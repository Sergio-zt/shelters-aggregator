"""Find coordinates of an address in Kyiv (OpenStreetMap / Nominatim).

Used by the admin panel to prefill a new shelter. The same rules as in the
script we used to fix the analyst data: search only inside Kyiv, expand short
words ("вул." -> "вулиця"), check that the result is really in Kyiv.
"""

import json
import re
import time
import urllib.parse
import urllib.request

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
# Nominatim asks every program to tell who it is
USER_AGENT = "shelter-aggregator-student-project"

# Kyiv borders: search only inside this box,
# otherwise Nominatim finds the same street name in another city
MIN_LATITUDE, MAX_LATITUDE = 50.2, 50.6
MIN_LONGITUDE, MAX_LONGITUDE = 30.2, 30.9

# Short words in addresses -> full words (OpenStreetMap knows full ones better)
SHORT_WORDS = {
    "вул.": "вулиця",
    "просп.": "проспект",
    "пр-т.": "проспект",
    "пр.": "проспект",
    "б-р": "бульвар",
    "бульв.": "бульвар",
    "бул.": "бульвар",
    "пров.": "провулок",
    "провул.": "провулок",
    "пл.": "площа",
    "Акад.": "Академіка",
}


def clean_address(address):
    """ "вул. Коновальця, 36 (корпус А)" -> "вулиця Коновальця, 36" """
    # Remove text in brackets and building parts at the end ("корп. 1")
    address = re.sub(r"\(.*?\)", "", address)
    address = re.sub(r",?\s*(корп|секц).*$", "", address)

    words = []
    for word in address.split():
        # "вул.," -> look for "вул.", then put the comma back
        comma = "," if word.endswith(",") else ""
        word = SHORT_WORDS.get(word.rstrip(","), word.rstrip(","))
        words.append(word + comma)
    return " ".join(words).strip(" ,")


def search(address):
    """Ask Nominatim once. Returns the first result in Kyiv or None."""
    params = {
        "q": address + ", Київ, Україна",
        "format": "json",
        # Several results: the first one can be outside Kyiv
        "limit": 5,
        # Return the city and the district of every result
        "addressdetails": 1,
        "countrycodes": "ua",
        # left, top, right, bottom
        "viewbox": f"{MIN_LONGITUDE},{MAX_LATITUDE},{MAX_LONGITUDE},{MIN_LATITUDE}",
        "bounded": 1,
    }
    url = NOMINATIM_URL + "?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})

    try:
        # Short timeout: the moderator is waiting for the page
        with urllib.request.urlopen(request, timeout=5) as response:
            results = json.load(response)
    except OSError, ValueError:
        # No internet, Nominatim is down or answered not JSON -> just not found
        return None

    # The box around Kyiv also has suburbs (Brovary, Irpin...)
    for result in results:
        if result.get("address", {}).get("city") == "Київ":
            return result
    return None


def find_coordinates(address):
    """Returns {"latitude", "longitude", "district"} or None if not found.

    "district" is like "Шевченківський" or None if Nominatim didn't return it.
    This function waits for the internet, so call it in a thread.
    """
    full = clean_address(address)
    # Second try without letters in the house number: "17-Б" -> "17"
    simple = re.sub(r"(\d+)[^,]*$", r"\1", full)

    variants = [full] if simple == full else [full, simple]
    for number, variant in enumerate(variants):
        if number > 0:
            # Nominatim rule: not more than 1 request per second
            time.sleep(1)
        result = search(variant)
        if result is not None:
            # "Шевченківський район" -> "Шевченківський"
            borough = result["address"].get("borough", "")
            district = borough.removesuffix(" район") or None
            return {
                "latitude": float(result["lat"]),
                "longitude": float(result["lon"]),
                "district": district,
            }
    return None
