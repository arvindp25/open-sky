from common.token_manager import TokenManager
from common.utills import save_json
from common.config import BASE_PATH
import requests

from datetime import datetime, timezone
FLIGHTS_URL = "https://opensky-network.org/api/flights"

def get_flights(airport, begin, end, flight_type):
    """
    Fetch arrival or departure flights.

    airport: ICAO airport code, e.g. VOBL
    begin: Unix epoch start time
    end: Unix epoch end time
    flight_type: arrival or departure
    """
    tokens  = TokenManager()

    if flight_type not in ("arrival", "departure"):
        raise ValueError("flight_type must be arrival or departure")

    endpoint = f"{FLIGHTS_URL}/{flight_type}"

    response = requests.get(
        endpoint,
        headers=tokens.headers(),
        params={
            "airport": airport,
            "begin": begin,
            "end": end
        },
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    # Partition date based on query start time
    query_date = datetime.fromtimestamp(
        begin, tz=timezone.utc
    ).strftime("%Y-%m-%d")

    file_path = (
        f"{BASE_PATH}/flights/{flight_type}/"
        f"airport={airport}/"
        f"dt={query_date}/"
        f"{begin}_{end}.json"
    )

    save_json(data, file_path)

    return data