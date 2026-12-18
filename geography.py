
import csv
import math
import re
from io import TextIOWrapper
from zipfile import ZipFile
from pathlib import Path


GAZETTEER_FILE = Path(__file__).resolve().parent / "2026_Gaz_place_national.zip"


def normalize_city(name):
    name = name.strip().lower()

    return re.sub(
        r"\s+(city|town|village|borough|municipality|cdp)$",
        "",
        name
    )


def load_places():
    places = {}

    with ZipFile(GAZETTEER_FILE) as archive:

        with archive.open("2026_Gaz_place_national.txt") as raw:

            reader = csv.DictReader(
                TextIOWrapper(raw, encoding="utf-8-sig"),
                delimiter="|"
            )

            for row in reader:

                city = normalize_city(row["NAME"])
                state = row["USPS"].strip().upper()

                coordinates = (
                    float(row["INTPTLAT"]),
                    float(row["INTPTLONG"])
                )

                places.setdefault((city, state), []).append(
                    coordinates
                )

    return places


def get_coordinates(places, city, state):
    matches = places.get(
        (normalize_city(city), state.strip().upper()),
        []
    )

    if len(matches) == 1:
        return matches[0]

    return None


def distance_miles(point1, point2):
    lat1, lon1 = map(math.radians, point1)
    lat2, lon2 = map(math.radians, point2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(lat1)
        * math.cos(lat2)
        * math.sin(dlon / 2) ** 2
    )

    a = max(0.0, min(1.0, a))

    return 3958.8 * 2 * math.asin(math.sqrt(a))


STATE_CODES = dict(
    item.split(":") for item in (
        "Alabama:AL|Alaska:AK|Arizona:AZ|Arkansas:AR|"
        "California:CA|Colorado:CO|Connecticut:CT|"
        "Delaware:DE|Florida:FL|Georgia:GA|Hawaii:HI|"
        "Idaho:ID|Illinois:IL|Indiana:IN|Iowa:IA|"
        "Kansas:KS|Kentucky:KY|Louisiana:LA|Maine:ME|"
        "Maryland:MD|Massachusetts:MA|Michigan:MI|"
        "Minnesota:MN|Mississippi:MS|Missouri:MO|"
        "Montana:MT|Nebraska:NE|Nevada:NV|"
        "New Hampshire:NH|New Jersey:NJ|New Mexico:NM|"
        "New York:NY|North Carolina:NC|North Dakota:ND|"
        "Ohio:OH|Oklahoma:OK|Oregon:OR|Pennsylvania:PA|"
        "Rhode Island:RI|South Carolina:SC|"
        "South Dakota:SD|Tennessee:TN|Texas:TX|Utah:UT|"
        "Vermont:VT|Virginia:VA|Washington:WA|"
        "West Virginia:WV|Wisconsin:WI|Wyoming:WY|"
        "District of Columbia:DC"
    ).lower().split("|")
)


def parse_location(location):

    if not isinstance(location, str):
        return None

    location = location.strip()

    if re.search(r"[;/|]|\bremote\b", location, re.I):
        return None

    location = re.sub(r"\([^()]*\)", "", location)

    parts = [
        part.strip()
        for part in location.split(",")
    ]

    if len(parts) not in (2, 3):
        return None

    if len(parts) == 3:
        if parts[2].lower() not in (
            "usa", "us", "united states",
            "united states of america"
        ):
            return None

    city = parts[0]
    state = parts[1].lower()

    state = STATE_CODES.get(state, state).upper()

    if state not in {
        code.upper() for code in STATE_CODES.values()
    }:
        return None

    return city, state


def parse_locations(location):

    if not isinstance(location, str):
        return []

    results = []

    for part in re.split(r"[;|/]", location):

        parsed = parse_location(part.strip())

        if parsed is not None and parsed not in results:
            results.append(parsed)

    return results


def minimum_distance(places, origin, location):

    distances = []

    for city, state in parse_locations(location):

        coordinates = get_coordinates(places, city, state)

        if coordinates is not None:
            distances.append(
                distance_miles(origin, coordinates)
            )

    return min(distances) if distances else None
