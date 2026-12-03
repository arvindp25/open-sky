from common.token_manager import TokenManager
from common.utills import save_json
from common.config import BASE_PATH
import requests

from datetime import datetime, timezone

STATES_URL = "https://opensky-network.org/api/states/all"


def get_states():
    """Fetch current aircraft states and save a timestamped snapshot."""
    tokens  = TokenManager()
    response = requests.get(
        STATES_URL,
        headers=tokens.headers(),
        timeout=60
    )
    response.raise_for_status()

    data = response.json()

    # API response timestamp (Unix epoch)
    snapshot_epoch = data["time"]

    # Convert epoch to UTC date
    snapshot_date = datetime.fromtimestamp(
        snapshot_epoch, tz=timezone.utc
    ).strftime("%Y-%m-%d")

    file_path = (
        f"{BASE_PATH}/states/"
        f"dt={snapshot_date}/"
        f"{snapshot_epoch}.json"
    )

    save_json(data, file_path)

    return data