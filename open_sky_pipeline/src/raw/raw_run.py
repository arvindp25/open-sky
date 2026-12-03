from datetime import datetime, timezone, timedelta
from ingest_flight import get_flights
from ingest_states import get_states

# 1. Current aircraft states
states_data = get_states()
# 2. Define flight query window (last 24 hours)
end = int(datetime.now(timezone.utc).timestamp())

begin = int(
    (datetime.now(timezone.utc) - timedelta(days=1)).timestamp()
)


# 3. Arrivals
arrival_data = get_flights(
    airport="VOBL",
    begin=begin,
    end=end,
    flight_type="arrival"
)


# 4. Departures
departure_data = get_flights(
    airport="VOBL",
    begin=begin,
    end=end,
    flight_type="departure"
)