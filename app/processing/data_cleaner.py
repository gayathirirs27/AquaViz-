
from typing import Any

from app.adapters.groundwater_adapter import adapt_groundwater_records


def clean_groundwater_data(
    payload: dict[str, Any],
) -> list[dict[str, Any]]:
    """Validate and normalize India-WRIS groundwater data."""

    if not isinstance(payload, dict):
        raise ValueError("Expected an India-WRIS JSON object.")

    status_code = payload.get("statusCode")
    records = payload.get("data")
    message = payload.get("message", "")

    # India-WRIS sometimes uses statusCode 500 for an empty result.
    if (
        status_code == 500
        and message == "No data found for the given criteria."
        and isinstance(records, list)
        and len(records) == 0
    ):
        return []

    if status_code != 200:
        raise ValueError("India-WRIS did not report a successful response.")


    records = payload.get("data")

    if not isinstance(records, list):
        raise ValueError("Expected 'data' to be a list.")

    valid_records = []

    for record in records:
        if not isinstance(record, dict):
            continue

        station_id = record.get("stationCode")
        observed_at = record.get("dataTime")
        water_level = record.get("dataValue")

        if station_id is None or observed_at is None or water_level is None:
            continue

        try:
            numeric_water_level = float(water_level)
        except (ValueError, TypeError):
            continue

        normalized_record = {
            **record,
            "dataValue": numeric_water_level,
        }

        valid_records.append(normalized_record)

    return adapt_groundwater_records(valid_records)
