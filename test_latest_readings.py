
from app.processing.latest_reading_processor import (
    get_latest_readings_per_station,
)


def test_latest_reading_per_station():
    records = [
        {
            "station_id": "ST001",
            "station_name": "Station A",
            "water_level": -9.8,
            "observed_at": "2026-10-10T00:00:00",
        },
        {
            "station_id": "ST001",
            "station_name": "Station A",
            "water_level": -10.4,
            "observed_at": "2026-10-18T00:00:00",
        },
        {
            "station_id": "ST002",
            "station_name": "Station B",
            "water_level": -6.2,
            "observed_at": "2026-10-12T00:00:00",
        },
        {
            "station_id": "ST002",
            "station_name": "Station B",
            "water_level": -6.5,
            "observed_at": "2026-10-17T00:00:00",
        },
    ]

    result = get_latest_readings_per_station(records)

    by_id = {record["station_id"]: record for record in result}

    assert len(result) == 2
    assert by_id["ST001"]["water_level"] == -10.4
    assert by_id["ST001"]["observed_at"] == "2026-10-18T00:00:00"
    assert by_id["ST002"]["water_level"] == -6.5
    assert by_id["ST002"]["observed_at"] == "2026-10-17T00:00:00"


if __name__ == "__main__":
    test_latest_reading_per_station()
    print("Latest-reading aggregation test passed!")
