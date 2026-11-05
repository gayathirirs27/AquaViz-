
from typing import Any


# Maps India-WRIS field names to AquaViz's internal field names.
GROUNDWATER_FIELD_MAP = {
    "stationCode": "station_id",
    "stationName": "station_name",
    "stationType": "station_type",
    "latitude": "latitude",
    "longitude": "longitude",
    "agencyName": "agency",
    "state": "state_name",
    "district": "district_name",
    "majorBasin": "major_basin",
    "tributary": "tributary",
    "dataAcquisitionMode": "acquisition_mode",
    "stationStatus": "station_status",
    "tehsil": "tehsil",
    "datatypeCode": "data_type_code",
    "description": "description",
    "dataValue": "water_level",
    "dataTime": "observed_at",
    "unit": "unit",
    "block": "block",
    "village": "village",
    "wellType": "well_type",
    "wellDepth": "well_depth",
    "wellAquiferType": "aquifer_type",
}


def adapt_groundwater_record(
    record: dict[str, Any],
) -> dict[str, Any]:
    """
    Convert one India-WRIS groundwater record into AquaViz's
    internal data format.

    Unknown source fields are ignored. Original values are preserved;
    this function does not change units, signs, or measurement values.
    """
    if not isinstance(record, dict):
        raise ValueError("Expected a groundwater record to be a dictionary.")

    return {
        internal_name: record[source_name]
        for source_name, internal_name in GROUNDWATER_FIELD_MAP.items()
        if source_name in record
    }


def adapt_groundwater_records(
    records: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Convert a list of India-WRIS records into AquaViz records."""
    if not isinstance(records, list):
        raise ValueError("Expected groundwater records to be a list.")

    return [
        adapt_groundwater_record(record)
        for record in records
        if isinstance(record, dict)
    ]
